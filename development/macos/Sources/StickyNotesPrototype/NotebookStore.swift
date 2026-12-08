import AppKit
import Foundation
import Combine

private struct CodexHookInstallation: Decodable {
    let schemaVersion: Int
    let projectRoot: String
    let hookScript: String
    let installedAt: Double
    let smokeVerifiedAt: Double
}

struct CodexHookEvent: Decodable, Equatable {
    let schemaVersion: Int
    let host: String
    let sessionID: String
    let event: String
    let status: String
    let updatedAt: Double
    let conversationID: String?
    let noteVersion: String?
    let outputBytes: Int?
}

@MainActor
final class NotebookStore: ObservableObject {
    @Published private(set) var notebook: Notebook
    @Published private(set) var errorMessage: String?
    @Published private(set) var isSaved = true
    @Published private(set) var canEdit = true
    @Published private(set) var integrationMessage: String?
    @Published private(set) var lastHostName: String?
    @Published private(set) var adapterSessionCount = 0
    @Published private(set) var claudeAutomaticSessionIDs: Set<String> = []
    @Published private(set) var codexHookAvailable = false
    @Published private(set) var codexHookProjectRoot: String?
    @Published private(set) var currentCodexHookEvent: CodexHookEvent?
    @Published private(set) var latestCodexMessage: CodexMessageActivity?
    @Published private(set) var codexTitleStatus = "pending"
    @Published private(set) var deliveredSnapshot: DeliveredSnapshot?
    @Published var setupProject = ""
    @Published private(set) var setupStatus = ""
    @Published private(set) var checkingSetup = false
    var isEditingInstruction = false
    let file: NotebookFile
    let bridge: AgentBridge
    private var polling: AnyCancellable?
    private var pendingInsert: InsertRequest?
    private var messageFollower = CodexMessageFollower()
    private var titleProcess: Process?
    private var lastTitleRefresh = Date.distantPast
    private var knownTitleSessions: Set<String> = []
    private var editKey: UUID?
    private var editGroup: UUID?
    private var lastEditAt = Date.distantPast
    private var setupProcess: Process?

    init(directory: URL) {
        file = NotebookFile(directory: directory)
        bridge = AgentBridge(directory: directory.appendingPathComponent("bridge"))
        do {
            notebook = try file.load()
        } catch {
            // Never silently replace malformed or newer data with an empty notebook.
            notebook = Notebook(conversations: [], selectedConversationID: nil)
            errorMessage = "Cannot read notes. Editing is stopped to protect the original file.\n\(error.localizedDescription)"
            canEdit = false
            isSaved = false
        }
        do {
            try bridge.prepare()
            if canEdit { persist() } else { try bridge.writeState(notebook, editable: false) }
        } catch { integrationMessage = error.localizedDescription }
        refreshCodexHookState()
        setupProject = codexHookProjectRoot ?? Self.sourceRoot.path
        polling = Timer.publish(every: 1, on: .main, in: .common).autoconnect().sink { [weak self] _ in
            self?.pollBridge()
        }
    }

    var current: Conversation? { notebook.selectedConversation }

    func tr(_ english: String, _ chinese: String) -> String {
        notebook.language == .chinese ? chinese : english
    }

    var connectionStatus: String {
        adapterSessionCount == 0 ? tr("No local adapters connected", "本地适配器未连接")
            : tr("\(adapterSessionCount) live adapter(s)", "\(adapterSessionCount) 个实时适配器")
    }

    func selectConversation(_ id: UUID?) {
        change { $0.selectedConversationID = id; $0.followActiveConversation = false }
    }

    func setFollowLatestMessage(_ enabled: Bool) {
        messageFollower.reset()
        change { $0.followActiveConversation = enabled }
        pollBridge()
    }

    func conversationLabel(_ conversation: Conversation) -> String {
        if conversation.host == .codex, conversation.hostTitle == nil, let session = conversation.hostSessionID,
           conversation.title == URL(fileURLWithPath: conversation.project).lastPathComponent + " · " + session.prefix(8) {
            return tr("Untitled Codex chat", "未命名 Codex 对话") + " · " + session.prefix(8)
        }
        let duplicates = notebook.conversations.filter { $0.title == conversation.title && $0.host == conversation.host }
        let suffix = duplicates.count > 1 ? " · \((conversation.hostSessionID ?? conversation.id.uuidString).prefix(8))" : ""
        return conversation.title + " · " + displayName(for: conversation.host) + suffix
    }

    var latestMessageDescription: String {
        guard let event = latestCodexMessage,
              let group = notebook.conversations.first(where: { $0.host == .codex && $0.hostSessionID == event.sessionID }) else {
            return tr("Waiting for a Codex message", "等待 Codex 消息")
        }
        let when = Date(timeIntervalSince1970: event.updatedAt).formatted(
            Date.FormatStyle(date: .abbreviated, time: .shortened)
                .locale(Locale(identifier: notebook.language == .chinese ? "zh_CN" : "en_US")))
        if group.id == notebook.selectedConversationID {
            return tr("Last message sent here · ", "最近消息发于此对话 · ") + when
        }
        return tr("Last message: ", "最近发消息：") + group.title + " · " + when
    }

    @discardableResult
    func change<T>(historyKey: UUID? = nil, reason: String = "Edit notes", _ operation: (inout Notebook) throws -> T) -> T? {
        guard canEdit else { return nil }
        do {
            var copy = notebook
            let result = try operation(&copy)
            let now = Date()
            for index in copy.conversations.indices {
                guard let previous = notebook.conversations.first(where: { $0.id == copy.conversations[index].id }),
                      previous.instructions != copy.conversations[index].instructions else { continue }
                let coalesced = historyKey != nil && historyKey == editKey && editGroup == previous.id
                    && now.timeIntervalSince(lastEditAt) < 2
                if !coalesced { copy.conversations[index].remember(previous.instructions, reason: reason, at: now.timeIntervalSince1970) }
                editKey = historyKey; editGroup = previous.id; lastEditAt = now
            }
            let live = bridge.sessions()
            let removed = notebook.conversations.filter { old in !copy.conversations.contains { $0.id == old.id } }
            if removed.contains(where: { old in live.contains { $0.host == old.host && $0.sessionID == old.hostSessionID } }) {
                errorMessage = tr("Disconnect the agent adapter before deleting its note group. Individual instructions can still be deleted.",
                                  "请先断开 agent 适配器，再删除对应便签分组。单条指令仍可随时删除。")
                return nil
            }
            try copy.validate()
            if copy.language != notebook.language { integrationMessage = nil }
            notebook = copy
            if let request = pendingInsert,
               notebook.deliveryBlock(for: UUID(uuidString: request.conversationID) ?? UUID()) == nil {
                bridge.cancel(request); pendingInsert = nil
                integrationMessage = tr("Pending insert cancelled. Previously inserted text stays in the agent draft.",
                                        "待插入请求已取消。已插入 agent 草稿的内容会保留。")
            }
            persist()
            refreshCodexHookState()
            return result
        } catch {
            errorMessage = message(for: error)
            return nil
        }
    }

    func persist() {
        guard canEdit else { return }
        do {
            try file.save(notebook)
            isSaved = true
            errorMessage = nil
            do { try bridge.writeState(notebook) }
            catch { integrationMessage = tr("Notes saved, but the adapter state could not be updated: ", "便签已保存，但适配器状态未能更新：") + error.localizedDescription }
        } catch {
            isSaved = false
            try? bridge.writeState(notebook, editable: false)
            if let request = pendingInsert { bridge.cancel(request); pendingInsert = nil }
            errorMessage = tr("Not saved to disk. Your text remains in this window.\n", "尚未保存到磁盘，文字仍保留在本窗口。\n") + error.localizedDescription
        }
    }

    func observeApplication(_ application: NSRunningApplication) {
        let name = application.localizedName ?? ""
        if application.bundleIdentifier == "com.openai.codex" {
            lastHostName = "Codex"
        } else if name.localizedCaseInsensitiveContains("codex") || name.localizedCaseInsensitiveContains("claude") {
            lastHostName = name
        }
        // App activation does not reveal the selected project, tab, or conversation.
    }

    func copyInstructions() {
        guard let block = current?.instructionBlock, !block.isEmpty else { return }
        NSPasteboard.general.clearContents()
        if NSPasteboard.general.setString(block, forType: .string) {
            integrationMessage = tr("Copied. Paste it into the conversation you choose.", "已复制。请粘贴到你选择的对话。")
        } else { integrationMessage = tr("Could not write to the clipboard.", "无法写入剪贴板。") }
    }

    func insertIntoAgent() {
        guard canEdit && isSaved, let conversation = current else { return }
        let session = bridge.sessions().first {
            $0.host == conversation.host && $0.sessionID == conversation.hostSessionID
        }
        let knownCodexHook = conversation.host == .codex && codexHookAvailable
            && currentCodexHookEvent?.sessionID == conversation.hostSessionID
            && currentCodexHookEvent != nil
        if session?.canInsertDraft == false || (session == nil && knownCodexHook) {
            integrationMessage = tr("This connection provides hooks, not draft editing. Use Copy, or use Automatic mode for Codex prompts.",
                                    "当前连接提供 hooks，不能编辑草稿。请使用复制，或在 Codex 中使用自动模式。")
            return
        }
        guard pendingInsert == nil else {
            integrationMessage = tr("Waiting for the current insert request.", "正在等待当前插入请求。")
            return
        }
        do {
            try bridge.writeState(notebook)
            let request = try bridge.enqueue(for: conversation, notebook: notebook)
            pendingInsert = request
            integrationMessage = targetLabel(for: request) + ": " + tr("Insert requested. Waiting for the adapter; nothing has been sent.",
                                    "已请求插入，等待适配器确认；没有发送消息。")
        } catch { integrationMessage = message(for: error) }
    }

    func stopBridge() {
        polling?.cancel()
        titleProcess?.terminate()
        setupProcess?.terminate()
        if let request = pendingInsert { bridge.cancel(request) }
        try? bridge.writeState(notebook, editable: false)
    }

    private func pollBridge() {
        refreshCodexHookState()
        let now = Date().timeIntervalSince1970
        let sessions = bridge.sessions(at: now)
        if adapterSessionCount != sessions.count { adapterSessionCount = sessions.count }
        let automaticClaude = Set(sessions.filter { $0.host == .claudeCode && $0.automaticContext == true }.map(\.sessionID))
        if claudeAutomaticSessionIDs != automaticClaude { claudeAutomaticSessionIDs = automaticClaude }
        let codexSessions = codexHookProjectRoot.map {
            CodexConversationSync.registrations(bridge: bridge, project: $0, at: now)
        } ?? []
        let registrations = sessions.filter { $0.host != .codex } + codexSessions
        let unbound = registrations.filter { session in
            !notebook.conversations.contains { $0.host == session.host && $0.hostSessionID == session.sessionID }
        }
        if canEdit && isSaved && !unbound.isEmpty {
            change { book in
                for session in unbound {
                    book.attachSession(host: session.host, sessionID: session.sessionID,
                                       title: session.title, projectRoot: session.projectRoot)
                }
            }
            if !notebook.followActiveConversation {
                integrationMessage = tr("A chat connected. Choose it by name, or enable Follow latest message.",
                                        "有对话已连接。可按名称选择，或开启跟随最近消息。")
            }
        }
        let latest = CodexConversationSync.latestMessage(bridge: bridge, sessions: codexSessions, at: now)
        if latestCodexMessage != latest { latestCodexMessage = latest }
        if canEdit && isSaved, let target = messageFollower.target(for: latest, notebook: notebook,
                                         editing: isEditingInstruction && NSApplication.shared.isActive),
           target != notebook.selectedConversationID {
            change { $0.selectedConversationID = target }
        }
        refreshCodexTitles()
        guard let request = pendingInsert else { return }
        if let result = bridge.result(for: request, at: now) {
            bridge.cancel(request); pendingInsert = nil
            integrationMessage = targetLabel(for: request) + ": " + (result.success
                ? tr("Adapter reports the notes are in the draft. No message was sent. ", "适配器确认便签已在草稿中，没有发送消息。")
                : tr("Insert failed. ", "插入失败。")) + String(result.message.prefix(300))
        } else if now > request.expiresAt {
            bridge.cancel(request); pendingInsert = nil
            integrationMessage = targetLabel(for: request) + ": " + tr("Insert timed out; the draft state is unknown. Check the agent before retrying.",
                                    "插入确认超时，草稿状态未知。重试前请先查看 agent。")
        }
    }

    private func refreshCodexTitles() {
        guard canEdit && isSaved, let project = codexHookProjectRoot,
              titleProcess == nil else { return }
        let ids = Set(notebook.conversations.compactMap { group -> String? in
            guard group.host == .codex, CodexConversationSync.isWithin(group.project, project: project) else { return nil }
            return group.hostSessionID
        })
        guard !ids.isEmpty else { return }
        let elapsed = Date().timeIntervalSince(lastTitleRefresh)
        guard elapsed >= 60 || (ids != knownTitleSessions && elapsed >= 5) else { return }
        let script = Self.sourceRoot.appendingPathComponent("development/integrations/codex/read_titles.py")
        guard FileManager.default.fileExists(atPath: script.path) else { return }
        lastTitleRefresh = Date(); knownTitleSessions = ids
        let process = Process()
        let pipe = Pipe()
        process.executableURL = URL(fileURLWithPath: "/usr/bin/python3")
        process.arguments = [script.path, "--project-root", project, "--bridge-directory", bridge.directory.path]
            + ids.sorted().flatMap { ["--session-id", $0] }
        process.currentDirectoryURL = URL(fileURLWithPath: project)
        process.standardOutput = pipe; process.standardError = FileHandle.nullDevice
        do { try process.run() }
        catch { codexTitleStatus = "unavailable"; return }
        titleProcess = process
        DispatchQueue.global(qos: .utility).async { [weak self] in
            let data = pipe.fileHandleForReading.readDataToEndOfFile()
            process.waitUntilExit()
            let result = data.count <= 1024 * 1024 ? try? JSONDecoder().decode(CodexTitleResult.self, from: data) : nil
            DispatchQueue.main.async { [weak self] in
                guard let self else { return }
                self.titleProcess = nil
                self.codexTitleStatus = result?.status ?? "unavailable"
                guard self.canEdit && self.isSaved, let result, result.schemaVersion == 1, result.status == "ok" else { return }
                var copy = self.notebook
                for title in result.titles where ids.contains(title.sessionID) {
                    guard !title.title.isEmpty, title.title.utf8.count <= 4096,
                          CodexConversationSync.isWithin(title.projectRoot, project: project),
                          let index = copy.conversations.firstIndex(where: {
                              $0.host == .codex && $0.hostSessionID == title.sessionID
                              && URL(fileURLWithPath: $0.project).resolvingSymlinksInPath().path == title.projectRoot
                          }) else { continue }
                    copy.conversations[index].updateHostTitle(title.title)
                }
                if copy != self.notebook { self.change { $0 = copy } }
            }
        }
    }

    private func refreshCodexHookState() {
        let runtime = bridge.directory.appendingPathComponent("codex-hook")
        let receipt: CodexHookInstallation? = readHookRecord(runtime.appendingPathComponent("installation.json"))
        let now = Date().timeIntervalSince1970
        var scriptIsDirectory: ObjCBool = false
        let available: Bool
        if let receipt {
            available = receipt.schemaVersion == 1
                && NSString(string: receipt.projectRoot).isAbsolutePath
                && NSString(string: receipt.hookScript).isAbsolutePath
                && receipt.installedAt.isFinite && receipt.installedAt > 0 && receipt.installedAt <= now + 5
                && receipt.smokeVerifiedAt.isFinite && receipt.smokeVerifiedAt > 0
                && receipt.smokeVerifiedAt <= now + 5
                && FileManager.default.fileExists(atPath: receipt.hookScript, isDirectory: &scriptIsDirectory)
                && !scriptIsDirectory.boolValue
        } else { available = false }
        if codexHookAvailable != available { codexHookAvailable = available }
        let project = available ? receipt?.projectRoot : nil
        if codexHookProjectRoot != project { codexHookProjectRoot = project }

        var matched: CodexHookEvent?
        if let conversation = current, conversation.host == .codex,
           let sessionID = conversation.hostSessionID, !sessionID.isEmpty {
            let key = AgentBridge.key(host: .codex, sessionID: sessionID)
            let path = runtime.appendingPathComponent("status").appendingPathComponent(key + ".json")
            if let event: CodexHookEvent = readHookRecord(path), event.schemaVersion == 1,
               event.host == "Codex", event.sessionID == sessionID,
               event.updatedAt.isFinite, event.updatedAt > 0, event.updatedAt <= now + 5,
               event.conversationID == nil || UUID(uuidString: event.conversationID!) == conversation.id {
                matched = event
            }
        }
        if currentCodexHookEvent != matched { currentCodexHookEvent = matched }
        let snapshot = current.flatMap { DeliveredSnapshot.read(runtime: runtime, group: $0) }
        if deliveredSnapshot != snapshot { deliveredSnapshot = snapshot }
    }

    private func readHookRecord<T: Decodable>(_ url: URL) -> T? {
        guard let attributes = try? FileManager.default.attributesOfItem(atPath: url.path),
              attributes[.type] as? FileAttributeType == .typeRegular,
              let size = attributes[.size] as? NSNumber, size.intValue <= 128 * 1024,
              let data = try? Data(contentsOf: url) else { return nil }
        return try? JSONDecoder().decode(T.self, from: data)
    }

    var codexHookEventDescription: String {
        guard let event = currentCodexHookEvent else {
            return tr("No hook event for this note group", "当前便签分组没有 hook 事件")
        }
        let description: String
        switch event.status {
        case "registered": description = tr("Session registered; no context added yet", "会话已注册，尚未附加上下文")
        case "context_prepared": description = tr("Context prepared for the host", "已为宿主准备上下文")
        case "context_restored": description = tr("Turn snapshot restored for the host", "已为宿主恢复本轮快照")
        case "manual_mode": description = tr("Manual mode; no automatic context", "手动模式，没有自动附加上下文")
        case "global_disabled": description = tr("Global switch off; no automatic context", "总开关关闭，没有自动附加上下文")
        case "group_disabled": description = tr("Note group paused; no automatic context", "便签分组已暂停，没有自动附加上下文")
        case "blocked_adapter_error", "error": description = tr("Hook error; check the event log", "Hook 出错，请查看事件记录")
        case "unbound": description = tr("Session was not bound to a note group", "该次事件中会话尚未绑定便签分组")
        case "empty": description = tr("No pinned instructions", "没有固定的指令")
        case "notebook_missing": description = tr("Notebook was not found", "未找到便签文件")
        case "no_active_snapshot": description = tr("No active turn snapshot to restore", "没有可恢复的本轮快照")
        case "compaction_observed": description = tr("Compaction observed", "已检测到上下文压缩")
        case "detached": description = tr("Session ended", "会话已结束")
        default: description = event.status
        }
        return "\(event.event) · \(description)"
    }

    private func targetLabel(for request: InsertRequest) -> String {
        let title = notebook.conversations.first { $0.id.uuidString == request.conversationID }?.title
            ?? request.conversationID
        return "\(title) · \(request.host.rawValue) · \(request.sessionID.prefix(8))"
    }

    private func message(for error: Error) -> String {
        guard notebook.language == .chinese else { return error.localizedDescription }
        switch error {
        case NoteError.missingConversation: return "找不到当前对话。"
        case NoteError.missingInstruction: return "这条指令已不存在。"
        case NoteError.invalidMerge: return "请先选择至少两条指令。"
        case NoteError.invalidSplit: return "至少需要两行非空文字才能拆分。"
        case AgentBridge.Failure.notConnected: return "当前便签没有连接可用的会话适配器。请使用复制，或先在对应 agent 对话中连接。"
        case AgentBridge.Failure.paused: return "便签递交已暂停。"
        case AgentBridge.Failure.noInstructions: return "请先添加一条指令。"
        case AgentBridge.Failure.oversized: return "便签内容超过原型的 256 KB 限制。"
        default: return error.localizedDescription
        }
    }

    func dismissError() {
        if isSaved { errorMessage = nil }
    }
}

extension NotebookStore {
    static var sourceRoot: URL {
        var path = URL(fileURLWithPath: #filePath)
        for _ in 0..<5 { path.deleteLastPathComponent() }
        return path
    }

    var automaticBytes: Int { current.map(AutomaticPayload.bytes) ?? 0 }
    var automaticTooLong: Bool { automaticBytes > AutomaticPayload.limit }
    var isCurrentProjectInScope: Bool {
        guard let group = current, let root = codexHookProjectRoot else { return false }
        return CodexConversationSync.isWithin(group.project, project: root)
    }

    func restoreRevision(_ revision: NoteRevision, groupID: UUID) {
        change(reason: "Restore notes") { book in
            guard let index = book.conversations.firstIndex(where: { $0.id == groupID }),
                  book.conversations[index].history.contains(revision) else { throw NoteError.missingConversation }
            book.conversations[index].instructions = revision.instructions
        }
    }

    func chooseSetupProject() {
        let panel = NSOpenPanel()
        panel.canChooseDirectories = true; panel.canChooseFiles = false; panel.allowsMultipleSelection = false
        panel.prompt = tr("Choose repository", "选择仓库")
        panel.begin { [weak self] response in
            guard response == .OK, let url = panel.url else { return }
            self?.setupProject = url.resolvingSymlinksInPath().path
            self?.setupStatus = ""
        }
    }

    private func quoted(_ value: String) -> String { "'" + value.replacingOccurrences(of: "'", with: "'\\''") + "'" }

    func setupCommand(apply: Bool = false) -> String {
        let script = Self.sourceRoot.appendingPathComponent("development/integrations/codex/install.py").path
        let report = Self.sourceRoot.appendingPathComponent("development/.runs/codex-smoke/report.json").path
        return "/usr/bin/python3 " + quoted(script) + " --project-root " + quoted(setupProject)
            + " --notebook " + quoted(file.url.path) + " --smoke-report " + quoted(report)
            + " --replace-existing" + (apply ? " --apply" : " --dry-run")
    }

    var connectionCommand: String {
        "/usr/bin/python3 " + quoted(Self.sourceRoot.appendingPathComponent("development/integrations/codex/connect_current.py").path)
            + " --data-directory " + quoted(file.directory.path)
    }

    func copyCommand(_ text: String) {
        NSPasteboard.general.clearContents()
        if NSPasteboard.general.setString(text, forType: .string) {
            setupStatus = tr("Command copied. Review it before running.", "命令已复制，请检查后运行。")
        }
    }

    func checkSetup() {
        guard !checkingSetup else { return }
        let project = setupProject
        let process = Process(); let pipe = Pipe()
        process.executableURL = URL(fileURLWithPath: "/usr/bin/python3")
        process.arguments = [Self.sourceRoot.appendingPathComponent("development/integrations/codex/doctor.py").path,
                             "--project-root", project, "--notebook", file.url.path]
        process.standardOutput = pipe; process.standardError = FileHandle.nullDevice
        do { try process.run() }
        catch { setupStatus = tr("Could not start local setup checks.", "无法启动本地连接检查。"); return }
        checkingSetup = true; setupProcess = process
        DispatchQueue.global(qos: .utility).asyncAfter(deadline: .now() + 10) {
            if process.isRunning { process.terminate() }
        }
        DispatchQueue.global(qos: .utility).async { [weak self] in
            let data = pipe.fileHandleForReading.readDataToEndOfFile(); process.waitUntilExit()
            struct Report: Decodable {
                struct Check: Decodable { let ok: Bool; let message: String }
                let checks: [Check]; let note: String
            }
            let report = data.count <= 262_144 ? try? JSONDecoder().decode(Report.self, from: data) : nil
            DispatchQueue.main.async {
                guard let self else { return }
                self.checkingSetup = false; self.setupProcess = nil
                guard self.setupProject == project else { return }
                self.setupStatus = report.map { r in r.checks.map { ($0.ok ? "✓ " : "• ") + $0.message }.joined(separator: "\n") + "\n\n" + r.note }
                    ?? self.tr("Setup check failed or timed out. Check Python and the source path.", "连接检查失败或超时，请检查 Python 和源码路径。")
                self.refreshCodexHookState()
            }
        }
    }
}
