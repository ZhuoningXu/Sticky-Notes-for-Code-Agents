import AppKit
import SwiftUI

// Avoid the newer SDK macro of the same name; retain the macOS 13 property wrapper.
private typealias ViewState<Value> = SwiftUI.State<Value>
private struct NoteSheetTarget: Identifiable { let id: UUID }

struct StickyNoteView: View {
    @ObservedObject var store: NotebookStore
    var showSettings: () -> Void
    @ViewState private var selecting = false
    @ViewState private var selected: Set<UUID> = []
    @ViewState private var newConversation = false
    @ViewState private var details: NoteSheetTarget?
    @FocusState private var editing: UUID?

    private var paper: Color {
        store.notebook.paperStyle == .yellow ? Color(red: 1, green: 0.97, blue: 0.78)
            : Color(nsColor: .windowBackgroundColor)
    }

    private var canInsert: Bool {
        store.canEdit && store.isSaved && store.notebook.isEnabled && store.current?.enabled == true
            && store.current?.host != .codex
            && store.current?.instructions.contains { !$0.text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty } == true
    }

    private var canCopy: Bool {
        store.current?.instructions.contains { !$0.text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty } == true
    }

    var body: some View {
        VStack(spacing: 0) {
            HStack(spacing: 8) {
                Picker(store.tr("Conversation", "对话"), selection: Binding(
                    get: { store.notebook.selectedConversationID },
                    set: { id in store.selectConversation(id); selected = [] }
                )) {
                    if store.notebook.conversations.isEmpty {
                        Text(store.tr("No conversations", "暂无对话")).tag(UUID?.none)
                    }
                    ForEach(store.notebook.conversations) { conversation in
                        Text(store.conversationLabel(conversation))
                            .tag(Optional(conversation.id))
                    }
                }
                .labelsHidden().pickerStyle(.menu).frame(maxWidth: .infinity, alignment: .leading)
                Button { store.setFollowLatestMessage(!store.notebook.followActiveConversation) } label: {
                    Image(systemName: store.notebook.followActiveConversation ? "arrow.triangle.2.circlepath.circle.fill" : "arrow.triangle.2.circlepath.circle")
                        .foregroundStyle(store.notebook.followActiveConversation ? Color.accentColor : .secondary)
                }
                .disabled(!store.codexHookAvailable || !store.canEdit)
                .help(store.notebook.followActiveConversation
                      ? store.tr("Following latest Codex message · Click to switch manually", "跟随最近 Codex 消息 · 点击改为手动切换")
                      : store.tr("Follow latest Codex message · Sidebar clicks are not detected", "跟随最近 Codex 消息 · 无法检测侧栏点击"))
                Toggle(store.tr("Enable Sticky Notes", "启用便签"), isOn: Binding(
                    get: { store.notebook.isEnabled },
                    set: { enabled in store.change { $0.isEnabled = enabled } }
                ))
                .labelsHidden().toggleStyle(.switch).controlSize(.mini)
                .help(store.tr("Turn note delivery on or off", "开启或暂停便签递交"))
                Button {
                    store.change { $0.alwaysOnTop.toggle() }
                } label: {
                    Image(systemName: store.notebook.alwaysOnTop ? "pin.fill" : "pin")
                        .foregroundStyle(store.notebook.alwaysOnTop ? Color.accentColor : .secondary)
                }
                .help(store.notebook.alwaysOnTop
                      ? store.tr("Turn off always on top", "关闭置顶")
                      : store.tr("Keep above ordinary windows", "置于普通窗口前方"))
                Button(action: showSettings) { Image(systemName: "gearshape") }
                    .help(store.tr("Settings", "管理与设置"))
            }
            .buttonStyle(.borderless).padding(.horizontal, 14).padding(.top, 8).padding(.bottom, 10)

            if let conversation = store.current {
                HStack {
                    Text(conversation.project.isEmpty
                         ? store.tr("Local conversation", "本地对话") : URL(fileURLWithPath: conversation.project).lastPathComponent)
                        .lineLimit(1)
                        .help(conversation.project)
                    Spacer(minLength: 2)
                    if !conversation.enabled { Text(store.tr("Paused", "已暂停")) }
                    if selecting { Text(store.tr("\(selected.count) selected", "已选 \(selected.count) 条")) }
                }
                .font(.caption).foregroundStyle(.secondary).padding(.horizontal, 16).padding(.bottom, 7)

                if conversation.host == .codex && conversation.hostSessionID != nil {
                    VStack(alignment: .leading, spacing: 3) {
                        Text(store.notebook.followActiveConversation
                             ? store.tr("Following latest message", "正在跟随最近消息")
                             : store.tr("Manual selection", "手动选择"))
                            .foregroundStyle(store.notebook.followActiveConversation ? Color.accentColor : .secondary)
                        Text(store.latestMessageDescription).foregroundStyle(.secondary).lineLimit(2)
                    }
                    .font(.system(size: 10)).frame(maxWidth: .infinity, alignment: .leading)
                    .padding(.horizontal, 16).padding(.bottom, 7)
                    .help(store.tr("This identifies the latest message, not the chat currently visible in Codex. Binding: ",
                                   "这里标识最近发消息的对话，不代表 Codex 当前显示的对话。绑定：") + (conversation.hostSessionID ?? ""))
                }

                ScrollView {
                    LazyVStack(spacing: 7) {
                        if conversation.instructions.isEmpty {
                            VStack(alignment: .leading, spacing: 8) {
                                Text(store.tr("What should this conversation remember?", "写下这段对话要记住的要求"))
                                    .font(.system(size: 15, weight: .medium))
                                Text(store.tr("One instruction per item. Edit whenever you need.", "一条一条记录，随时修改。"))
                                    .font(.system(size: 13)).foregroundStyle(.secondary)
                            }
                            .frame(maxWidth: .infinity, alignment: .leading).padding(.vertical, 28)
                        }
                        ForEach(conversation.instructions) { instruction in
                            instructionRow(instruction, conversation: conversation)
                        }
                    }
                    .padding(.horizontal, 12).padding(.top, 4).padding(.bottom, 14)
                }
                .id(conversation.id)
            } else {
                Spacer()
                Text(store.tr("Create a local conversation first", "先创建一个本地对话")).foregroundStyle(.secondary)
                Button(store.tr("Create conversation", "创建对话")) { newConversation = true }.padding(.top, 7)
                Spacer()
            }

            if let message = store.integrationMessage {
                Text(message).font(.system(size: 11)).foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading).textSelection(.enabled)
                    .padding(.horizontal, 14).padding(.vertical, 7)
            }
            if let error = store.errorMessage {
                HStack(alignment: .top, spacing: 6) {
                    Image(systemName: "exclamationmark.triangle.fill")
                    Text(error).textSelection(.enabled).frame(maxWidth: .infinity, alignment: .leading)
                    if store.canEdit && !store.isSaved { Button(store.tr("Retry", "重试")) { store.persist() } }
                    if store.isSaved { Button { store.dismissError() } label: { Image(systemName: "xmark") } }
                }
                .font(.caption).foregroundStyle(.red).padding(10).background(.red.opacity(0.07))
            }

            Divider().opacity(0.5)
            HStack(spacing: 9) {
                Button { addInstruction() } label: { Label(store.tr("Add", "添加指令"), systemImage: "plus") }
                    .disabled(store.current == nil || !store.canEdit)
                Spacer()
                if selecting {
                    Button(store.tr("Merge \(selected.count)", "合并 \(selected.count) 条")) { mergeSelection() }
                        .disabled(selected.count < 2)
                    Button(store.tr("Done", "完成")) { selecting = false; selected = [] }
                } else {
                    Button { store.copyInstructions() } label: {
                        Label(store.tr("Copy", "复制"), systemImage: "doc.on.doc")
                    }
                    .disabled(!canCopy)
                    .help(store.tr("Copy this conversation's instructions to the clipboard", "把当前对话的指令复制到剪贴板"))
                    Button { editing = nil; store.insertIntoAgent() } label: {
                        Label(store.tr("Insert", "插入"), systemImage: "arrow.up.doc")
                    }
                    .disabled(!canInsert)
                    .help(store.tr("Insert into the connected agent conversation explicitly bound to these notes. Does not send.", "插入到已连接且明确绑定当前便签的 agent 对话，不会发送。"))
                    Menu {
                        Button(store.tr("Delivery & history…", "递交详情与历史…")) {
                            editing = nil
                            if let id = store.current?.id { details = NoteSheetTarget(id: id) }
                        }.disabled(store.current == nil)
                        Button(store.tr("Select and merge instructions", "选择并合并指令")) { selecting = true }
                            .disabled(store.current?.instructions.count ?? 0 < 2)
                        Button(store.tr("New conversation…", "新建对话…")) { newConversation = true }
                        if let conversation = store.current {
                            Button(conversation.enabled
                                   ? store.tr("Pause this conversation", "暂停当前对话")
                                   : store.tr("Enable this conversation", "启用当前对话")) {
                                store.change { book in
                                    if let index = book.conversations.firstIndex(where: { $0.id == conversation.id }) {
                                        book.conversations[index].enabled.toggle()
                                    }
                                }
                            }
                        }
                        Divider()
                        Button(store.tr("Settings…", "管理与设置…"), action: showSettings)
                    } label: { Image(systemName: "ellipsis.circle") }
                    .menuStyle(.borderlessButton).fixedSize().help(store.tr("Organize notes and conversations", "整理指令与对话"))
                }
            }
            .buttonStyle(.borderless).font(.system(size: 12)).padding(.horizontal, 14).padding(.vertical, 11)
            if store.current?.host == .codex {
                HStack {
                    Text("\(store.automaticBytes) / 2,000 " + store.tr("bytes", "字节"))
                        .foregroundStyle(store.automaticTooLong ? Color.red : .secondary)
                    Spacer()
                    Button(store.tr("Details", "详情")) {
                        editing = nil
                        if let id = store.current?.id { details = NoteSheetTarget(id: id) }
                    }.buttonStyle(.link)
                }.font(.system(size: 11)).padding(.horizontal, 15).padding(.bottom, 5)
            }
            HStack(spacing: 5) {
                Circle().fill(store.automaticTooLong ? Color.red : (store.isSaved ? Color.gray : Color.orange)).frame(width: 5, height: 5)
                Text(footerText).lineLimit(2)
                Spacer(minLength: 0)
            }
            .font(.system(size: 10)).foregroundStyle(.secondary)
            .padding(.horizontal, 15).padding(.bottom, 10)
        }
        .background(paper)
        .preferredColorScheme(store.notebook.paperStyle == .yellow ? .light : nil)
        .sheet(isPresented: $newConversation) { NewConversationView(store: store) }
        .sheet(item: $details) { target in NoteDetailsView(store: store, groupID: target.id) }
        .onChange(of: store.notebook.selectedConversationID) { _ in
            selected = []; selecting = false; editing = nil
        }
        .onChange(of: editing) { store.isEditingInstruction = $0 != nil }
        .onDisappear { store.isEditingInstruction = false }
    }

    private var footerText: String {
        if !store.isSaved { return store.tr("Not saved", "尚未保存") }
        if !store.notebook.isEnabled { return store.tr("Saved locally · Delivery paused", "已保存到本机 · 递交已暂停") }
        if store.current?.enabled == false { return store.tr("This note group is paused", "当前便签分组已暂停") }
        if store.current?.host == .claudeCode {
            if let sessionID = store.current?.hostSessionID, store.claudeAutomaticSessionIDs.contains(sessionID) {
                return store.tr("Claude Automatic on · See /sticky-status for delivery", "Claude 自动递交已开启 · 用 /sticky-status 查看递交结果")
            }
            return store.tr("Claude: Insert, or /sticky-auto on with Bridge 0.3+", "Claude：点 Insert，或在 Bridge 0.3+ 中运行 /sticky-auto on")
        }
        if store.current?.host == .codex && store.automaticTooLong {
            return store.tr("Saved · Too long for Automatic; shorten notes", "已保存 · 超出自动递交长度，请精简")
        }
        if store.notebook.deliveryMode == .automatic {
            guard store.current?.host == .codex else {
                return store.tr("Automatic supports Codex only · Use Copy or Insert", "自动模式仅支持 Codex · 请使用复制或插入")
            }
            guard store.codexHookAvailable else { return store.tr("Codex hooks not configured", "Codex hooks 尚未配置") }
            guard let sessionID = store.current?.hostSessionID, !sessionID.isEmpty else {
                return store.tr("Bind a Codex conversation to apply notes", "请绑定 Codex 对话后应用便签")
            }
            guard store.isCurrentProjectInScope else { return store.tr("Outside the configured repository", "不在配置的仓库范围内") }
            guard store.automaticBytes > 0 else { return store.tr("No instructions to load", "没有可加载的指令") }
            if let snapshot = store.deliveredSnapshot, let group = store.current, snapshot.matches(group) {
                return store.tr("Saved · Matches last prepared snapshot", "已保存 · 与最近准备的快照一致")
            }
            return store.tr("Saved · Waiting for next Codex prompt", "已保存 · 等待下一次 Codex 输入")
        }
        return store.tr("Manual mode · Not sent", "手动模式 · 未发送")
    }

    @ViewBuilder
    private func instructionRow(_ instruction: Instruction, conversation: Conversation) -> some View {
        HStack(alignment: .top, spacing: 7) {
            if selecting {
                Button {
                    if selected.contains(instruction.id) { selected.remove(instruction.id) }
                    else { selected.insert(instruction.id) }
                } label: {
                    Image(systemName: selected.contains(instruction.id) ? "checkmark.circle.fill" : "circle")
                        .foregroundStyle(selected.contains(instruction.id) ? Color.accentColor : .secondary)
                }.buttonStyle(.plain).padding(.top, 5)
            } else {
                Text("•").font(.system(size: 15)).foregroundStyle(.secondary).padding(.top, 3)
            }
            TextEditor(text: Binding(
                get: { store.notebook.conversations.first { $0.id == conversation.id }?
                    .instructions.first { $0.id == instruction.id }?.text ?? instruction.text },
                set: { text in
                    store.change(historyKey: instruction.id) { try $0.updateInstruction(instruction.id, text: text, in: conversation.id) }
                }
            ))
            .font(.system(size: 14)).scrollContentBackground(.hidden)
            .frame(minHeight: 32, idealHeight: editorHeight(instruction.text), maxHeight: editorHeight(instruction.text))
            .focused($editing, equals: instruction.id)
            .disabled(!store.canEdit || selecting)
            .accessibilityLabel(store.tr("Instruction", "指令内容"))
            Menu {
                Button(store.tr("Split by non-empty lines", "按非空行拆分")) {
                    if store.change(reason: "Split instruction", { try $0.splitLines(instruction.id, in: conversation.id) }) != nil {
                        selected.remove(instruction.id)
                    }
                }
                .disabled(instruction.text.components(separatedBy: .newlines)
                    .filter { !$0.trimmingCharacters(in: .whitespaces).isEmpty }.count < 2)
                Button(store.tr("Select and merge…", "选择并合并…")) { selecting = true; selected.insert(instruction.id) }
                Divider()
                Button(store.tr("Delete instruction", "删除指令"), role: .destructive) {
                    store.change(reason: "Delete instruction") { try $0.removeInstruction(instruction.id, from: conversation.id) }
                    selected.remove(instruction.id)
                }
            } label: { Image(systemName: "ellipsis") }
            .menuStyle(.borderlessButton).frame(width: 15).padding(.top, 5)
            .help(store.tr("Split or delete this instruction", "拆分或删除这条指令"))
        }
        .padding(.horizontal, 8).padding(.vertical, 7)
        .background(RoundedRectangle(cornerRadius: 8)
            .fill(selected.contains(instruction.id) ? Color.accentColor.opacity(0.12) : .white.opacity(0.32)))
        .contextMenu {
            Button(store.tr("Split by non-empty lines", "按非空行拆分")) {
                store.change(reason: "Split instruction") { try $0.splitLines(instruction.id, in: conversation.id) }
            }
            Button(store.tr("Select and merge…", "选择并合并…")) { selecting = true; selected.insert(instruction.id) }
            Button(store.tr("Delete instruction", "删除指令"), role: .destructive) {
                store.change(reason: "Delete instruction") { try $0.removeInstruction(instruction.id, from: conversation.id) }
            }
        }
    }

    private func editorHeight(_ text: String) -> CGFloat {
        let lines = text.components(separatedBy: .newlines)
            .reduce(0) { $0 + max(1, Int(ceil(Double($1.count) / 21))) }
        return min(160, max(36, CGFloat(lines) * 20 + 10))
    }

    private func addInstruction() {
        guard let id = store.current?.id else { return }
        if let added = store.change(reason: "Add instruction", { try $0.addInstruction("", to: id) }) { editing = added }
    }

    private func mergeSelection() {
        guard let id = store.current?.id else { return }
        if let merged = store.change(reason: "Merge instructions", { try $0.merge(selected, in: id) }) {
            selected = []; selecting = false; editing = merged
        }
    }
}

struct NewConversationView: View {
    @ObservedObject var store: NotebookStore
    @Environment(\.dismiss) private var dismiss
    @ViewState private var title = ""
    @ViewState private var project = ""
    @ViewState private var host: Host = .codex

    var body: some View {
        VStack(alignment: .leading, spacing: 15) {
            Text(store.tr("New local conversation", "新建本地对话")).font(.title3.bold())
            Text(store.tr("Creates a note group. It is not a verified agent conversation binding.", "这里只创建便签分组，尚未核验真实 agent 对话绑定。"))
                .font(.caption).foregroundStyle(.secondary)
            TextField(store.tr("Conversation name", "对话名称"), text: $title)
            Picker(store.tr("Agent", "工具"), selection: $host) {
                ForEach(Host.allCases) { Text(store.displayName(for: $0)).tag($0) }
            }
            TextField(store.tr("Project name or path (optional)", "项目名称或路径（可选）"), text: $project)
            HStack {
                Spacer()
                Button(store.tr("Cancel", "取消")) { dismiss() }.keyboardShortcut(.cancelAction)
                Button(store.tr("Create", "创建")) {
                    let name = title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
                        ? store.tr("New conversation", "新对话") : title
                    store.change { $0.addConversation(title: name, host: host, project: project) }
                    dismiss()
                }.keyboardShortcut(.defaultAction).disabled(!store.canEdit)
            }
        }.padding(24).frame(width: 390)
    }
}

struct ManagementView: View {
    @ObservedObject var store: NotebookStore
    @ViewState private var newConversation = false
    @ViewState private var pendingDeletion: Conversation?

    var body: some View {
        TabView {
            general.tabItem { Label(store.tr("General", "通用"), systemImage: "gearshape") }
            ConnectionSetupView(store: store).tabItem { Label(store.tr("Connection", "连接"), systemImage: "link") }
            conversations.tabItem { Label(store.tr("Conversations", "对话"), systemImage: "bubble.left.and.bubble.right") }
            integration.tabItem { Label(store.tr("Integration", "集成"), systemImage: "puzzlepiece.extension") }
        }
        .padding(18).frame(minWidth: 580, minHeight: 460)
        .sheet(isPresented: $newConversation) { NewConversationView(store: store) }
        .alert(store.tr("Delete all local notes in this conversation?", "删除这个对话的全部本地便签？"), isPresented: Binding(
            get: { pendingDeletion != nil }, set: { if !$0 { pendingDeletion = nil } }
        )) {
            Button(store.tr("Cancel", "取消"), role: .cancel) { pendingDeletion = nil }
            Button(store.tr("Delete", "删除"), role: .destructive) {
                if let id = pendingDeletion?.id { store.change { try $0.removeConversation(id) } }
                pendingDeletion = nil
            }
        } message: {
            Text(store.tr("This removes the local note group. It does not edit agent history.", "此操作删除本地便签分组，不会修改 agent 的聊天历史。"))
        }
    }

    private var general: some View {
        Form {
            Section(store.tr("Preferences", "偏好设置")) {
                Picker(store.tr("Language", "语言"), selection: Binding(
                    get: { store.notebook.language }, set: { language in store.change { $0.language = language } }
                )) {
                    Text(store.displayName(for: AppLanguage.english)).tag(AppLanguage.english)
                    Text(store.displayName(for: AppLanguage.chinese)).tag(AppLanguage.chinese)
                }
                Toggle(store.tr("Enable Sticky Notes", "启用便签"), isOn: Binding(
                    get: { store.notebook.isEnabled }, set: { enabled in store.change { $0.isEnabled = enabled } }
                ))
            }
            Section(store.tr("Note window", "便签窗口")) {
                Toggle(store.tr("Keep above ordinary windows", "始终置于普通窗口前方"), isOn: Binding(
                    get: { store.notebook.alwaysOnTop }, set: { enabled in store.change { $0.alwaysOnTop = enabled } }
                ))
                Picker(store.tr("Paper", "纸张"), selection: Binding(
                    get: { store.notebook.paperStyle }, set: { style in store.change { $0.paperStyle = style } }
                )) { ForEach(PaperStyle.allCases) { Text(store.displayName(for: $0)).tag($0) } }
                Text(store.tr("Drag the top to move; drag an edge to resize. Full-screen and Spaces behavior still needs testing.", "拖动顶部移动便签，拖动边缘调整大小。全屏和不同桌面上的行为还需测试。"))
                    .font(.caption).foregroundStyle(.secondary)
            }
            Section(store.tr("Local data", "本地数据")) {
                Text(store.file.url.path).font(.caption.monospaced()).textSelection(.enabled)
                Text(store.isSaved
                     ? store.tr("Saved in the prototype's own JSON file", "已保存到原型专用 JSON")
                     : store.tr("Unsaved changes: see the note window for details", "存在未保存内容，请返回便签查看错误"))
                    .font(.caption).foregroundStyle(store.isSaved ? .secondary : Color.red)
            }
        }.formStyle(.grouped)
    }

    private var conversations: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text(store.tr("Each group is separate. App detection alone does not verify a conversation binding.", "每组便签相互独立。检测到应用不等于核验了对话绑定。"))
                .font(.caption).foregroundStyle(.secondary)
            List {
                ForEach(store.notebook.conversations) { conversation in
                    HStack(alignment: .top, spacing: 10) {
                        VStack(alignment: .leading, spacing: 5) {
                            TextField(store.tr("Conversation name", "对话名称"), text: Binding(
                                get: { store.notebook.conversations.first { $0.id == conversation.id }?.title ?? "" },
                                set: { title in store.change { book in
                                    if let index = book.conversations.firstIndex(where: { $0.id == conversation.id }) {
                                        book.conversations[index].title = title
                                        book.conversations[index].followsHostTitle = false
                                    }
                                } }
                            ))
                            if let hostTitle = conversation.hostTitle {
                                Text(store.tr("Codex title: ", "Codex 标题：") + hostTitle)
                                    .font(.caption).foregroundStyle(.secondary)
                                if conversation.followsHostTitle == false {
                                    Button(store.tr("Use Codex title", "使用 Codex 标题")) {
                                        store.change { book in
                                            if let index = book.conversations.firstIndex(where: { $0.id == conversation.id }) {
                                                book.conversations[index].followsHostTitle = true
                                                book.conversations[index].updateHostTitle(hostTitle)
                                            }
                                        }
                                    }.font(.caption)
                                }
                            }
                            Text(store.tr("\(store.displayName(for: conversation.host)) · \(conversation.instructions.count) instructions",
                                          "\(store.displayName(for: conversation.host)) · \(conversation.instructions.count) 条指令"))
                                .font(.caption).foregroundStyle(.secondary)
                        }
                        Toggle(store.tr("Enabled", "启用"), isOn: Binding(
                            get: { store.notebook.conversations.first { $0.id == conversation.id }?.enabled ?? false },
                            set: { enabled in store.change { book in
                                if let index = book.conversations.firstIndex(where: { $0.id == conversation.id }) {
                                    book.conversations[index].enabled = enabled
                                }
                            } }
                        )).labelsHidden().toggleStyle(.switch).controlSize(.mini)
                            .help(store.tr("Enable notes for this conversation", "启用当前对话的便签"))
                        Button(store.tr("View", "查看")) { store.selectConversation(conversation.id) }
                        Button { pendingDeletion = conversation } label: { Image(systemName: "trash") }
                            .help(store.tr("Delete this local conversation", "删除这个本地对话"))
                    }.padding(.vertical, 4)
                }
            }
            Button(store.tr("New local conversation…", "新建本地对话…")) { newConversation = true }
                .disabled(!store.canEdit)
        }.padding(12)
    }

    private var integration: some View {
        Form {
            Section(store.tr("Delivery", "递交方式")) {
                Picker(store.tr("Codex delivery mode", "Codex 递交模式"), selection: Binding(
                    get: { store.notebook.deliveryMode }, set: { mode in store.change { $0.deliveryMode = mode } }
                )) {
                    Text(store.displayName(for: DeliveryMode.manual)).tag(DeliveryMode.manual)
                    Text(store.displayName(for: DeliveryMode.automatic)).tag(DeliveryMode.automatic)
                }
                .disabled(!store.codexHookAvailable || !store.canEdit)
                Text(store.tr("This setting controls Codex hooks. For Claude Bridge 0.3+, run /sticky-auto on in the connected chat to add saved notes on each Send, or /sticky-auto off to use Insert. The global and conversation switches apply to both hosts.", "此设置控制 Codex hooks。Claude Bridge 0.3+ 请在已连接的对话中运行 /sticky-auto on，每次发送时附加已保存便签；/sticky-auto off 切回 Insert。总开关和分组开关对两者都生效。"))
                    .font(.caption).foregroundStyle(.secondary)
                    .lineLimit(nil).fixedSize(horizontal: false, vertical: true)
                    .frame(maxWidth: .infinity, alignment: .leading)
                if !store.codexHookAvailable {
                    Text(store.tr("Automatic mode unlocks after the Codex hooks are installed and a live smoke check is recorded for this data directory.", "安装 Codex hooks 并在当前数据目录记录实际连通检查后，才能开启自动模式。"))
                        .font(.caption).foregroundStyle(.secondary)
                        .lineLimit(nil).fixedSize(horizontal: false, vertical: true)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
                Text(store.tr("Insert still needs a matching draft adapter and never sends. Codex hooks cannot edit a draft; Copy remains a separate clipboard action.", "插入仍需要匹配的草稿适配器，不会发送。Codex hooks 不能编辑草稿；复制是独立的剪贴板操作。"))
                    .font(.caption).foregroundStyle(.secondary)
                    .lineLimit(nil).fixedSize(horizontal: false, vertical: true)
                    .frame(maxWidth: .infinity, alignment: .leading)
                Text(store.tr("Automatic context is currently limited to 2,000 UTF-8 bytes including its wrapper. Shorten long notes; the hook will not silently truncate them.", "自动上下文目前限制为包含包装在内的 2,000 个 UTF-8 字节。过长时请精简便签，hook 不会静默截断。"))
                    .font(.caption).foregroundStyle(.secondary)
                    .lineLimit(nil).fixedSize(horizontal: false, vertical: true)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            Section(store.tr("Conversation", "对话")) {
                Toggle(store.tr("Follow latest Codex message", "跟随最近 Codex 消息"), isOn: Binding(
                    get: { store.notebook.followActiveConversation },
                    set: { store.setFollowLatestMessage($0) }
                )).disabled(!store.codexHookAvailable || !store.canEdit)
                Text(store.tr("Switches after you send a message in a connected Codex chat in this project. Clicking a chat in the Codex sidebar is not detected. Selecting a group manually turns following off; editing a note delays switching.", "在本项目已连接的 Codex 对话发送消息后，自动切换便签。无法检测仅点击 Codex 侧栏的切换。手动选择分组会关闭跟随；编辑便签时会延后切换。"))
                    .font(.caption).foregroundStyle(.secondary)
                    .lineLimit(nil).fixedSize(horizontal: false, vertical: true)
                    .frame(maxWidth: .infinity, alignment: .leading)
                LabeledContent(store.tr("Chat titles", "对话标题")) {
                    Text(store.codexTitleStatus == "ok"
                         ? store.tr("Synced from Codex", "已从 Codex 同步")
                         : store.tr("Waiting or unavailable · names can be edited", "等待同步或暂不可用 · 可手动命名"))
                        .font(.caption).foregroundStyle(.secondary)
                }
                Text(store.tr("Add instructions manually. The app does not synchronize or read the full agent input.", "指令由用户手动添加，不会同步或读取完整的 agent 输入框。"))
                    .font(.caption).foregroundStyle(.secondary)
                    .lineLimit(nil).fixedSize(horizontal: false, vertical: true)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            Section(store.tr("Organize notes with AI · Planned", "用 AI 整理便签 · 规划中")) {
                Text(store.tr("An optional low-cost model could shorten or organize notes when you ask. You would preview a candidate and confirm it before any change; the original text would be kept.", "后续可选用低成本模型，在用户手动触发后压缩或整理便签。先预览候选内容，再确认修改，并保留原文。"))
                    .font(.caption).foregroundStyle(.secondary)
                    .lineLimit(nil).fixedSize(horizontal: false, vertical: true)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            Section(store.tr("Status", "状态")) {
                LabeledContent(store.tr("Codex hooks", "Codex hooks")) {
                    Text(store.codexHookAvailable
                         ? store.tr("Configured", "已配置") : store.tr("Not configured", "尚未配置"))
                        .foregroundStyle(.secondary)
                }
                if let projectRoot = store.codexHookProjectRoot {
                    LabeledContent(store.tr("Codex project", "Codex 项目")) {
                        Text(projectRoot).font(.caption).lineLimit(1).truncationMode(.middle)
                            .textSelection(.enabled).help(projectRoot)
                    }
                }
                if store.current?.host == .codex, store.current?.hostSessionID != nil {
                    VStack(alignment: .leading, spacing: 5) {
                        Text(store.tr("Last hook event for this group", "当前分组最近的 hook 事件")).font(.caption)
                        Text(store.codexHookEventDescription).font(.caption).foregroundStyle(.secondary)
                            .lineLimit(nil).fixedSize(horizontal: false, vertical: true)
                            .frame(maxWidth: .infinity, alignment: .leading)
                    }
                }
                LabeledContent(store.tr("Local adapter", "本地适配器")) {
                    Text(store.connectionStatus).foregroundStyle(.secondary)
                }
                LabeledContent(store.tr("Bound session", "绑定会话")) {
                    if let sessionID = store.current?.hostSessionID, !sessionID.isEmpty {
                        Text(sessionID).font(.caption.monospaced()).lineLimit(1)
                            .truncationMode(.middle).textSelection(.enabled).help(sessionID)
                    } else {
                        Text(store.tr("Not bound", "尚未绑定")).foregroundStyle(.secondary)
                    }
                }
                LabeledContent(store.tr("Last detected agent app", "最近检测到的 agent 应用")) {
                    Text(store.lastHostName ?? store.tr("None detected", "尚未检测到"))
                }
                LabeledContent(store.tr("MCP", "MCP")) {
                    Text(store.tr("Check the agent's MCP connection", "请在 agent 中检查 MCP 连接"))
                        .foregroundStyle(.secondary)
                }
                if let message = store.integrationMessage {
                    Text(message).font(.caption).textSelection(.enabled)
                        .lineLimit(nil).fixedSize(horizontal: false, vertical: true)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
                Text(store.tr("Saving or inserting a note does not mean the model has followed it.", "保存或插入便签不代表模型已经遵守要求。"))
                    .font(.caption).foregroundStyle(.secondary)
                    .lineLimit(nil).fixedSize(horizontal: false, vertical: true)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
        }.formStyle(.grouped)
    }
}
