import Foundation
import CryptoKit

enum AutomaticPayload {
    static let limit = 2000
    // Python str.strip() whitespace, matching the existing hook exactly.
    static let whitespace = CharacterSet(charactersIn: "\u{0009}\u{000A}\u{000B}\u{000C}\u{000D}\u{001C}\u{001D}\u{001E}\u{001F}\u{0020}\u{0085}\u{00A0}\u{1680}\u{2000}\u{2001}\u{2002}\u{2003}\u{2004}\u{2005}\u{2006}\u{2007}\u{2008}\u{2009}\u{200A}\u{2028}\u{2029}\u{202F}\u{205F}\u{3000}")

    static func hasText(_ text: String) -> Bool { !text.trimmingCharacters(in: whitespace).isEmpty }
    static func preview(_ group: Conversation) -> String {
        guard !group.instructionBlock.isEmpty else { return "" }
        // The real hook substitutes a 16-character hash. This placeholder has the same byte length.
        return "Sticky Notes for this Codex turn. Snapshot version: 0000000000000000.\n" + group.instructionBlock
    }
    static func bytes(_ group: Conversation) -> Int { preview(group).utf8.count }
    static func hash(_ text: String) -> String {
        SHA256.hash(data: Data(text.utf8)).map { String(format: "%02x", $0) }.joined()
    }
}

struct DeliveredSnapshot: Decodable, Equatable {
    let schemaVersion: Int
    let host: String
    let sessionID: String
    let conversationID: String
    let turnID: String
    let version: String
    let context: String
    let contentHash: String
    let outputBytes: Int
    let createdAt: Double

    static func read(runtime: URL, group: Conversation, now: Double = Date().timeIntervalSince1970) -> DeliveredSnapshot? {
        guard group.host == .codex, let session = group.hostSessionID else { return nil }
        let key = AgentBridge.key(host: .codex, sessionID: session)
        struct Pointer: Decodable { let sessionID: String; let turnID: String?; let snapshot: String? }
        guard let bytes = CodexConversationSync.smallFile(runtime.appendingPathComponent("active/\(key).json")),
              let pointer = try? JSONDecoder().decode(Pointer.self, from: bytes),
              pointer.sessionID == session, let turn = pointer.turnID, let stored = pointer.snapshot else { return nil }
        let expected = runtime.appendingPathComponent("snapshots/\(key)/\(AutomaticPayload.hash(turn)).json")
        guard stored == expected.path,
              let data = CodexConversationSync.smallFile(expected),
              let snapshot = try? JSONDecoder().decode(Self.self, from: data),
              snapshot.schemaVersion == 1, snapshot.host == "Codex", snapshot.sessionID == session,
              snapshot.conversationID == group.id.uuidString, snapshot.turnID == turn,
              snapshot.createdAt.isFinite, snapshot.createdAt > 0, snapshot.createdAt <= now + 5,
              snapshot.outputBytes == snapshot.context.utf8.count, snapshot.outputBytes <= AutomaticPayload.limit,
              snapshot.contentHash == AutomaticPayload.hash(snapshot.context) else { return nil }
        return snapshot
    }

    func matches(_ group: Conversation) -> Bool {
        !group.instructionBlock.isEmpty && context == "Sticky Notes for this Codex turn. Snapshot version: \(version.prefix(16)).\n" + group.instructionBlock
    }
}
