import CryptoKit
import Foundation

// Experimental local transport. A host adapter must explicitly attach its own session.
// Neither a process name nor a heartbeat identifies the selected conversation in another app.
struct AgentSession: Codable, Equatable {
    var schemaVersion = 1
    var host: Host
    var sessionID: String
    var projectRoot: String
    var title: String
    var canInsertDraft: Bool
    var attached: Bool
    var updatedAt: Double
    var automaticContext: Bool? = nil

    var key: String { AgentBridge.key(host: host, sessionID: sessionID) }

    func isLive(at now: Double) -> Bool {
        schemaVersion == 1 && attached && host != .other && !sessionID.isEmpty
            && sessionID.utf8.count <= 4096 && now - updatedAt <= 10 && updatedAt - now <= 5
    }
}

struct InsertRequest: Codable, Equatable {
    var schemaVersion = 1
    var requestID: String
    var host: Host
    var sessionID: String
    var conversationID: String
    var text: String
    var createdAt: Double
    var expiresAt: Double
}

struct InsertResult: Codable {
    var schemaVersion = 1
    var requestID: String
    var sessionID: String
    var success: Bool
    var message: String
    var updatedAt: Double
}

struct BridgeState: Codable {
    struct Binding: Codable {
        var host: Host
        var sessionID: String
        var conversationID: String
        var enabled: Bool
    }
    var schemaVersion = 1
    var enabled: Bool
    var updatedAt: Double
    var bindings: [Binding]
}

struct AgentBridge {
    enum Failure: LocalizedError {
        case notConnected, paused, noInstructions, oversized
        var errorDescription: String? {
            switch self {
            case .notConnected: return "No live adapter is attached to this note group. Use Copy, or connect the matching agent session first."
            case .paused: return "Note delivery is paused."
            case .noInstructions: return "Add an instruction first."
            case .oversized: return "The note block exceeds the prototype's 256 KB limit."
            }
        }
    }

    let directory: URL
    private let manager = FileManager.default

    static func key(host: Host, sessionID: String) -> String {
        SHA256.hash(data: Data((host.rawValue + "\n" + sessionID).utf8))
            .map { String(format: "%02x", $0) }.joined()
    }

    func prepare() throws {
        for name in ["sessions", "commands", "results"] {
            try manager.createDirectory(at: directory.appendingPathComponent(name), withIntermediateDirectories: true)
        }
    }

    func sessions(at now: Double = Date().timeIntervalSince1970) -> [AgentSession] {
        let files = (try? manager.contentsOfDirectory(at: directory.appendingPathComponent("sessions"),
                                                     includingPropertiesForKeys: nil)) ?? []
        return files.compactMap { url -> AgentSession? in
            guard url.pathExtension == "json", let session: AgentSession = read(url),
                  session.isLive(at: now), url.deletingPathExtension().lastPathComponent == session.key else { return nil }
            return session
        }.sorted { $0.key < $1.key }
    }

    func writeState(_ notebook: Notebook, editable: Bool = true, at now: Double = Date().timeIntervalSince1970) throws {
        let bindings = notebook.conversations.compactMap { conversation -> BridgeState.Binding? in
            guard let sessionID = conversation.hostSessionID else { return nil }
            return .init(host: conversation.host, sessionID: sessionID,
                         conversationID: conversation.id.uuidString, enabled: conversation.enabled)
        }
        try write(BridgeState(enabled: editable && notebook.isEnabled, updatedAt: now, bindings: bindings),
                  to: directory.appendingPathComponent("state.json"))
    }

    func enqueue(for conversation: Conversation, notebook: Notebook,
                 at now: Double = Date().timeIntervalSince1970) throws -> InsertRequest {
        guard notebook.isEnabled && conversation.enabled else { throw Failure.paused }
        guard let text = notebook.deliveryBlock(for: conversation.id) else { throw Failure.noInstructions }
        guard text.utf8.count <= 256 * 1024 else { throw Failure.oversized }
        guard let sessionID = conversation.hostSessionID,
              sessions(at: now).contains(where: {
                  $0.host == conversation.host && $0.sessionID == sessionID && $0.canInsertDraft
              }) else { throw Failure.notConnected }
        let request = InsertRequest(requestID: UUID().uuidString, host: conversation.host, sessionID: sessionID,
                                    conversationID: conversation.id.uuidString, text: text,
                                    createdAt: now, expiresAt: now + 15)
        try write(request, to: commandURL(for: request))
        return request
    }

    func result(for request: InsertRequest, at now: Double = Date().timeIntervalSince1970) -> InsertResult? {
        let url = directory.appendingPathComponent("results").appendingPathComponent(request.requestID + ".json")
        guard let result: InsertResult = read(url), result.schemaVersion == 1,
              result.requestID == request.requestID, result.sessionID == request.sessionID,
              result.updatedAt >= request.createdAt, result.updatedAt <= request.expiresAt,
              result.updatedAt <= now + 5 else { return nil }
        return result
    }

    func cancel(_ request: InsertRequest) {
        let url = commandURL(for: request)
        // Do not remove a command which another client has replaced.
        guard let stored: InsertRequest = read(url), stored.requestID == request.requestID else { return }
        try? manager.removeItem(at: url)
    }

    private func commandURL(for request: InsertRequest) -> URL {
        directory.appendingPathComponent("commands")
            .appendingPathComponent(Self.key(host: request.host, sessionID: request.sessionID) + ".json")
    }

    private func read<T: Decodable>(_ url: URL) -> T? {
        guard let attributes = try? manager.attributesOfItem(atPath: url.path),
              attributes[.type] as? FileAttributeType == .typeRegular,
              let size = attributes[.size] as? NSNumber, size.intValue <= 1024 * 1024,
              let data = try? Data(contentsOf: url) else { return nil }
        // Host-side writes may be non-atomic. An incomplete record is retried next poll.
        return try? JSONDecoder().decode(T.self, from: data)
    }

    private func write<T: Encodable>(_ value: T, to url: URL) throws {
        let encoder = JSONEncoder(); encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        try encoder.encode(value).write(to: url, options: .atomic)
    }
}
