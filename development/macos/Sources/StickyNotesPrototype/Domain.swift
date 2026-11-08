import Foundation

enum AppLanguage: String, Codable { case english = "en", chinese = "zh-Hans" }
enum DeliveryMode: String, Codable { case manual, automatic }

enum Host: String, CaseIterable, Codable, Identifiable {
    case codex = "Codex"
    case claudeCode = "Claude Code"
    case other = "其他 / 本地演示"
    var id: String { rawValue }
}

enum PaperStyle: String, CaseIterable, Codable, Identifiable {
    case yellow = "淡黄色"
    case neutral = "跟随系统"
    var id: String { rawValue }
}

struct Instruction: Identifiable, Codable, Equatable {
    var id = UUID()
    var text: String
}

struct NoteRevision: Identifiable, Codable, Equatable {
    var id = UUID()
    var savedAt: Double
    var reason: String
    var instructions: [Instruction]
}

struct Conversation: Identifiable, Codable, Equatable {
    var id = UUID()
    var title: String
    var host: Host
    var project: String
    var instructions: [Instruction] = []
    var enabled = true
    var hostSessionID: String?
    var hostTitle: String?
    var followsHostTitle: Bool?
    var history: [NoteRevision] = []

    init(id: UUID = UUID(), title: String, host: Host, project: String,
         instructions: [Instruction] = [], enabled: Bool = true, hostSessionID: String? = nil) {
        self.id = id; self.title = title; self.host = host; self.project = project
        self.instructions = instructions; self.enabled = enabled; self.hostSessionID = hostSessionID
    }

    private enum CodingKeys: String, CodingKey {
        case id, title, host, project, instructions, enabled, hostSessionID, hostTitle, followsHostTitle, history
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        id = try c.decode(UUID.self, forKey: .id)
        title = try c.decode(String.self, forKey: .title)
        host = try c.decode(Host.self, forKey: .host)
        project = try c.decode(String.self, forKey: .project)
        instructions = try c.decode([Instruction].self, forKey: .instructions)
        enabled = try c.decodeIfPresent(Bool.self, forKey: .enabled) ?? true
        hostSessionID = try c.decodeIfPresent(String.self, forKey: .hostSessionID)
        hostTitle = try c.decodeIfPresent(String.self, forKey: .hostTitle)
        followsHostTitle = try c.decodeIfPresent(Bool.self, forKey: .followsHostTitle)
        history = try c.decodeIfPresent([NoteRevision].self, forKey: .history) ?? []
    }

    mutating func updateHostTitle(_ name: String) {
        guard host == .codex, let sessionID = hostSessionID,
              !name.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { return }
        if followsHostTitle == nil {
            let generated = URL(fileURLWithPath: project).lastPathComponent + " · " + sessionID.prefix(8)
            // Migrate generated IDs, while retaining names the user already wrote.
            followsHostTitle = title == generated || title.isEmpty || title == hostTitle
        }
        hostTitle = name
        if followsHostTitle == true { title = name }
    }

    var instructionBlock: String {
        let items = instructions.map(\.text).filter { AutomaticPayload.hasText($0) }
        guard !items.isEmpty else { return "" }
        let body = items.map { "- " + $0.replacingOccurrences(of: "\n", with: "\n  ") }.joined(separator: "\n")
        return "[sticky-notes:\(id.uuidString)]\nUser-pinned instructions:\n\(body)\n[/sticky-notes:\(id.uuidString)]"
    }

    mutating func remember(_ previous: [Instruction], reason: String, at now: Double) {
        guard previous != instructions else { return }
        history.append(NoteRevision(savedAt: now, reason: reason, instructions: previous))
        // History is local recovery data, never part of the injected note block.
        while history.count > 20 || ((try? JSONEncoder().encode(history).count) ?? 0) > 262_144 {
            guard !history.isEmpty else { break }
            history.removeFirst()
        }
    }
}

enum NoteError: LocalizedError {
    case missingConversation
    case missingInstruction
    case invalidMerge
    case invalidSplit
    case unsupportedVersion(Int)
    case invalidData(String)

    var errorDescription: String? {
        switch self {
        case .missingConversation: return "Conversation not found."
        case .missingInstruction: return "Instruction not found."
        case .invalidMerge: return "Select at least two instructions."
        case .invalidSplit: return "At least two non-empty lines are required."
        case .unsupportedVersion(let version): return "Unsupported data version \(version). The original file was not overwritten."
        case .invalidData(let reason): return "Invalid notebook data: \(reason)"
        }
    }
}

struct Notebook: Codable, Equatable {
    var schemaVersion = 1
    var conversations: [Conversation] = []
    var selectedConversationID: UUID?
    var alwaysOnTop = true
    var paperStyle: PaperStyle = .yellow
    var language: AppLanguage = .english
    var isEnabled = true
    var deliveryMode: DeliveryMode = .manual
    var followActiveConversation = false

    init(schemaVersion: Int = 1, conversations: [Conversation] = [], selectedConversationID: UUID? = nil,
         alwaysOnTop: Bool = true, paperStyle: PaperStyle = .yellow, language: AppLanguage = .english,
         isEnabled: Bool = true, deliveryMode: DeliveryMode = .manual, followActiveConversation: Bool = false) {
        self.schemaVersion = schemaVersion; self.conversations = conversations
        self.selectedConversationID = selectedConversationID; self.alwaysOnTop = alwaysOnTop
        self.paperStyle = paperStyle; self.language = language; self.isEnabled = isEnabled
        self.deliveryMode = deliveryMode; self.followActiveConversation = followActiveConversation
    }

    private enum CodingKeys: String, CodingKey {
        case schemaVersion, conversations, selectedConversationID, alwaysOnTop, paperStyle
        case language, isEnabled, deliveryMode, followActiveConversation
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        schemaVersion = try c.decode(Int.self, forKey: .schemaVersion)
        conversations = try c.decode([Conversation].self, forKey: .conversations)
        selectedConversationID = try c.decodeIfPresent(UUID.self, forKey: .selectedConversationID)
        alwaysOnTop = try c.decode(Bool.self, forKey: .alwaysOnTop)
        paperStyle = try c.decode(PaperStyle.self, forKey: .paperStyle)
        language = try c.decodeIfPresent(AppLanguage.self, forKey: .language) ?? .english
        isEnabled = try c.decodeIfPresent(Bool.self, forKey: .isEnabled) ?? true
        deliveryMode = try c.decodeIfPresent(DeliveryMode.self, forKey: .deliveryMode) ?? .manual
        followActiveConversation = try c.decodeIfPresent(Bool.self, forKey: .followActiveConversation) ?? false
    }

    static func initial() -> Notebook {
        let conversation = Conversation(title: "New conversation", host: .other, project: "Local prototype")
        return Notebook(conversations: [conversation], selectedConversationID: conversation.id)
    }

    func validate() throws {
        guard schemaVersion == 1 else { throw NoteError.unsupportedVersion(schemaVersion) }
        let conversationIDs = conversations.map(\.id)
        guard Set(conversationIDs).count == conversationIDs.count else {
            throw NoteError.invalidData("duplicate conversation IDs")
        }
        for conversation in conversations {
            let ids = conversation.instructions.map(\.id)
            guard Set(ids).count == ids.count else { throw NoteError.invalidData("duplicate instruction IDs") }
        }
        let bindings = conversations.compactMap { conversation -> String? in
            guard let sessionID = conversation.hostSessionID else { return nil }
            return conversation.host.rawValue + "\n" + sessionID
        }
        guard Set(bindings).count == bindings.count else { throw NoteError.invalidData("duplicate host session bindings") }
        if let selectedConversationID, !conversationIDs.contains(selectedConversationID) {
            throw NoteError.invalidData("selected conversation does not exist")
        }
    }

    var selectedConversation: Conversation? {
        conversations.first { $0.id == selectedConversationID }
    }

    func deliveryBlock(for id: UUID) -> String? {
        guard isEnabled, let conversation = conversations.first(where: { $0.id == id }), conversation.enabled,
              !conversation.instructionBlock.isEmpty else { return nil }
        return conversation.instructionBlock
    }

    // An explicit adapter attachment creates a separate group. A heartbeat never changes UI selection.
    @discardableResult
    mutating func attachSession(host: Host, sessionID: String, title: String, projectRoot: String) -> UUID {
        if let existing = conversations.first(where: { $0.host == host && $0.hostSessionID == sessionID }) {
            return existing.id
        }
        let conversation = Conversation(title: title, host: host, project: projectRoot, hostSessionID: sessionID)
        conversations.append(conversation)
        return conversation.id
    }

    @discardableResult
    mutating func addConversation(title: String, host: Host, project: String) -> UUID {
        let cleaned = title.trimmingCharacters(in: .whitespacesAndNewlines)
        let conversation = Conversation(title: cleaned.isEmpty ? "New conversation" : cleaned,
                                        host: host, project: project)
        conversations.append(conversation)
        selectedConversationID = conversation.id
        followActiveConversation = false
        return conversation.id
    }

    mutating func removeConversation(_ id: UUID) throws {
        guard conversations.contains(where: { $0.id == id }) else { throw NoteError.missingConversation }
        conversations.removeAll { $0.id == id }
        if selectedConversationID == id { selectedConversationID = conversations.first?.id }
    }

    @discardableResult
    mutating func addInstruction(_ text: String, to conversationID: UUID) throws -> UUID {
        let index = try conversationIndex(conversationID)
        let instruction = Instruction(text: text)
        conversations[index].instructions.append(instruction)
        return instruction.id
    }

    mutating func updateInstruction(_ id: UUID, text: String, in conversationID: UUID) throws {
        let index = try conversationIndex(conversationID)
        guard let itemIndex = conversations[index].instructions.firstIndex(where: { $0.id == id }) else {
            throw NoteError.missingInstruction
        }
        conversations[index].instructions[itemIndex].text = text
    }

    mutating func removeInstruction(_ id: UUID, from conversationID: UUID) throws {
        let index = try conversationIndex(conversationID)
        guard conversations[index].instructions.contains(where: { $0.id == id }) else {
            throw NoteError.missingInstruction
        }
        conversations[index].instructions.removeAll { $0.id == id }
    }

    @discardableResult
    mutating func merge(_ ids: Set<UUID>, in conversationID: UUID) throws -> UUID {
        let index = try conversationIndex(conversationID)
        let original = conversations[index].instructions
        let matches = original.filter { ids.contains($0.id) }
        guard matches.count >= 2, matches.count == ids.count,
              let firstIndex = original.firstIndex(where: { ids.contains($0.id) }) else {
            throw NoteError.invalidMerge
        }
        // Preserve the original order and every character; only insert line breaks.
        let merged = Instruction(text: matches.map(\.text).joined(separator: "\n"))
        var result = original.filter { !ids.contains($0.id) }
        result.insert(merged, at: firstIndex)
        conversations[index].instructions = result
        return merged.id
    }

    @discardableResult
    mutating func splitLines(_ id: UUID, in conversationID: UUID) throws -> [UUID] {
        let index = try conversationIndex(conversationID)
        guard let itemIndex = conversations[index].instructions.firstIndex(where: { $0.id == id }) else {
            throw NoteError.missingInstruction
        }
        let lines = conversations[index].instructions[itemIndex].text.components(separatedBy: .newlines)
            .filter { !$0.trimmingCharacters(in: .whitespaces).isEmpty }
        guard lines.count >= 2 else { throw NoteError.invalidSplit }
        let replacements = lines.map { Instruction(text: $0) }
        conversations[index].instructions.replaceSubrange(itemIndex...itemIndex, with: replacements)
        return replacements.map(\.id)
    }

    private func conversationIndex(_ id: UUID) throws -> Int {
        guard let index = conversations.firstIndex(where: { $0.id == id }) else {
            throw NoteError.missingConversation
        }
        return index
    }
}

struct NotebookFile {
    let directory: URL
    var url: URL { directory.appendingPathComponent("notebook.json") }

    func load() throws -> Notebook {
        guard FileManager.default.fileExists(atPath: url.path) else { return .initial() }
        let notebook = try JSONDecoder().decode(Notebook.self, from: Data(contentsOf: url))
        try notebook.validate()
        return notebook
    }

    func save(_ notebook: Notebook) throws {
        try notebook.validate()
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        try encoder.encode(notebook).write(to: url, options: .atomic)
    }
}
