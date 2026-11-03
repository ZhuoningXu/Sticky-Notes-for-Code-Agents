import Foundation

struct CodexMessageActivity: Codable, Equatable {
    let schemaVersion: Int
    let host: String
    let sessionID: String
    let event: String
    let turnID: String?
    let updatedAt: Double
}

struct CodexTitleResult: Decodable {
    struct Title: Decodable {
        let sessionID: String
        let projectRoot: String
        let title: String
    }
    let schemaVersion: Int
    let status: String
    let titles: [Title]
}

// Metadata from our registered hook sessions. Neither recency nor a heartbeat
// identifies the chat currently visible in Codex's desktop window.
enum CodexConversationSync {
    static func isWithin(_ path: String, project: String) -> Bool {
        guard NSString(string: path).isAbsolutePath else { return false }
        let root = URL(fileURLWithPath: project).resolvingSymlinksInPath().standardized.path
        let candidate = URL(fileURLWithPath: path).resolvingSymlinksInPath().standardized.path
        return candidate == root || candidate.hasPrefix(root + "/")
    }

    static func registrations(bridge: AgentBridge, project: String, at now: Double) -> [AgentSession] {
        let directory = bridge.directory.appendingPathComponent("sessions")
        let paths = (try? FileManager.default.contentsOfDirectory(at: directory,
                      includingPropertiesForKeys: nil)) ?? []
        return paths.compactMap { path -> AgentSession? in
            guard let data = smallFile(path), let session = try? JSONDecoder().decode(AgentSession.self, from: data),
                  path.pathExtension == "json", path.deletingPathExtension().lastPathComponent == session.key,
                  session.schemaVersion == 1, session.host == .codex, session.attached,
                  UUID(uuidString: session.sessionID) != nil,
                  session.updatedAt.isFinite, session.updatedAt > 0, session.updatedAt <= now + 5,
                  isWithin(session.projectRoot, project: project) else { return nil }
            // Hook registrations survive idle time; this does NOT make a draft adapter live.
            return session
        }.sorted { $0.sessionID < $1.sessionID }
    }

    static func latestMessage(bridge: AgentBridge, sessions: [AgentSession], at now: Double) -> CodexMessageActivity? {
        let path = bridge.directory.appendingPathComponent("codex-hook/events.jsonl")
        guard let handle = try? FileHandle(forReadingFrom: path) else { return nil }
        defer { try? handle.close() }
        guard let size = try? handle.seekToEnd() else { return nil }
        let start = size > 262_144 ? size - 262_144 : 0
        guard (try? handle.seek(toOffset: start)) != nil,
              let data = try? handle.readToEnd() else { return nil }
        let ids = Set(sessions.map(\.sessionID))
        var lines = data.split(separator: 10)
        if start > 0, !lines.isEmpty { lines.removeFirst() }
        return lines.compactMap { line -> CodexMessageActivity? in
            guard let event = try? JSONDecoder().decode(CodexMessageActivity.self, from: Data(line)),
                  event.schemaVersion == 1, event.host == "Codex", event.event == "UserPromptSubmit",
                  ids.contains(event.sessionID), event.turnID?.isEmpty == false,
                  event.updatedAt.isFinite, event.updatedAt > 0, event.updatedAt <= now + 5 else { return nil }
            return event
        }.max { $0.updatedAt < $1.updatedAt }
    }

    static func smallFile(_ path: URL) -> Data? {
        guard let attrs = try? FileManager.default.attributesOfItem(atPath: path.path),
              attrs[.type] as? FileAttributeType == .typeRegular,
              let bytes = attrs[.size] as? NSNumber, bytes.intValue <= 128 * 1024 else { return nil }
        return try? Data(contentsOf: path)
    }
}

// UI selection only. Injection continues to use the exact hook session binding.
struct CodexMessageFollower {
    private var handled: CodexMessageActivity?

    mutating func reset() { handled = nil }

    mutating func target(for event: CodexMessageActivity?, notebook: Notebook, editing: Bool) -> UUID? {
        guard notebook.followActiveConversation, !editing, let event, event != handled,
              let group = notebook.conversations.first(where: {
                  $0.host == .codex && $0.hostSessionID == event.sessionID
              }) else { return nil }
        if let handled, event.updatedAt <= handled.updatedAt { return nil }
        handled = event
        return group.id
    }
}
