import Foundation

enum SelfCheck {
    struct Failure: LocalizedError {
        let detail: String
        var errorDescription: String? { detail }
    }

    @MainActor
    static func run(in parentDirectory: URL) throws {
        let directory = parentDirectory.appendingPathComponent("self-check-\(UUID().uuidString)")
        defer { try? FileManager.default.removeItem(at: directory) }
        var checks = 0
        func expect(_ condition: @autoclosure () -> Bool, _ message: String) throws {
            guard condition() else { throw Failure(detail: message) }
            checks += 1
        }
        var book = Notebook(conversations: [], selectedConversationID: nil)
        let a = book.addConversation(title: "对话 A", host: .codex, project: "项目")
        let first = try book.addInstruction("不要新增依赖", to: a)
        let keep = try book.addInstruction("保持 API", to: a)
        let third = try book.addInstruction("  保留缩进  ", to: a)
        let b = book.addConversation(title: "对话 B", host: .claudeCode, project: "项目")
        let bNote = try book.addInstruction("只属于 B", to: b)
        try expect(book.selectedConversationID == b, "创建对话后未正确切换")
        try book.updateInstruction(first, text: "允许新增依赖", in: a)
        try expect(book.conversations[0].instructions[0].text == "允许新增依赖", "编辑未生效")
        try expect(book.conversations[1].instructions == [Instruction(id: bNote, text: "只属于 B")],
                   "同项目的对话发生数据串用")
        let merged = try book.merge([first, third], in: a)
        try expect(book.conversations[0].instructions.map(\.text) == ["允许新增依赖\n  保留缩进  ", "保持 API"],
                   "合并未保留原文或顺序")
        let split = try book.splitLines(merged, in: a)
        try expect(split.count == 2 && book.conversations[0].instructions.map(\.text) == ["允许新增依赖", "  保留缩进  ", "保持 API"],
                   "拆分未按非空行保留文字")
        let beforeInvalid = book
        do {
            _ = try book.splitLines(keep, in: a)
            throw Failure(detail: "单行拆分应拒绝")
        } catch NoteError.invalidSplit { }
        try expect(book == beforeInvalid, "失败操作修改了数据")
        try book.removeInstruction(keep, from: a)
        try expect(!book.conversations[0].instructions.contains { $0.id == keep }, "删除未生效")
        let file = NotebookFile(directory: directory)
        try file.save(book)
        let loaded = try file.load()
        try expect(loaded == book, "JSON 持久化不能完整恢复对话、原文、ID 或设置")
        // Upgrade a real version-1 shape without losing IDs, note text, or selected group.
        var legacy = try JSONSerialization.jsonObject(with: JSONEncoder().encode(book)) as! [String: Any]
        for key in ["language", "isEnabled", "deliveryMode", "followActiveConversation"] { legacy.removeValue(forKey: key) }
        legacy["conversations"] = (legacy["conversations"] as! [[String: Any]]).map { original in
            var value = original; value.removeValue(forKey: "enabled"); value.removeValue(forKey: "hostSessionID")
            return value
        }
        let migrated = try JSONDecoder().decode(Notebook.self, from: JSONSerialization.data(withJSONObject: legacy))
        try expect(migrated == book && migrated.language == .english && migrated.isEnabled,
                   "Legacy notebook migration changed notes or did not set safe defaults")
        var delivery = book
        delivery.selectedConversationID = a
        let originalInstructions = delivery.conversations[0].instructions
        try expect(delivery.deliveryBlock(for: a)?.contains("保持 API") == false,
                   "A deleted instruction appeared in the delivery block")
        delivery.isEnabled = false
        try expect(delivery.deliveryBlock(for: a) == nil && delivery.conversations[0].instructions == originalInstructions,
                   "Global pause did not gate delivery or removed notes")
        delivery.isEnabled = true; delivery.conversations[0].enabled = false
        try expect(delivery.deliveryBlock(for: a) == nil && delivery.deliveryBlock(for: b) != nil,
                   "Per-conversation pause leaked into another group")
        delivery.conversations[0].enabled = true
        delivery.language = .chinese
        try expect(delivery.conversations[0].instructions == originalInstructions,
                   "Changing interface language changed user text")
        try checkBridge(in: directory.appendingPathComponent("bridge"), expect: expect)
        try checkCodexFollowing(in: directory.appendingPathComponent("following"), expect: expect)
        try checkConnectedDeletion(in: directory.appendingPathComponent("store"), expect: expect)
        try checkHistoryAndDelivery(in: directory.appendingPathComponent("recovery"), expect: expect)
        try book.removeConversation(a)
        try expect(book.conversations.map(\.id) == [b] && book.conversations[0].instructions[0].id == bNote,
                   "删除一个对话影响了另一个对话")
        try book.removeConversation(b)
        try expect(book.selectedConversationID == nil && book.conversations.isEmpty, "最后一个对话未正确删除")
        try Data("{broken json".utf8).write(to: file.url, options: .atomic)
        do {
            _ = try file.load()
            throw Failure(detail: "损坏的数据应报错")
        } catch is DecodingError { }
        let corruptedContent = try String(contentsOf: file.url, encoding: .utf8)
        try expect(corruptedContent == "{broken json", "读取损坏文件时覆盖了原文")
        print("PASS: \(checks) local checks (editing, isolation, migration, language, pause, bridge targeting, acknowledgements, persistence).")
        print("No real agent, API, hook or model was used. Temporary check data was removed.")
    }

    @MainActor
    private static func checkHistoryAndDelivery(in directory: URL,
                                                expect: (@autoclosure () -> Bool, String) throws -> Void) throws {
        let store = NotebookStore(directory: directory)
        defer { store.stopBridge() }
        let a = store.current!.id
        let note = store.change(reason: "Add instruction") { try $0.addInstruction("Keep the API", to: a) }!
        let b = store.change { $0.addConversation(title: "Independent", host: .codex, project: "/repo-b") }!
        store.change { try $0.addInstruction("Only B", to: b) }
        store.selectConversation(a)
        let historyCount = store.current!.history.count
        store.change(historyKey: note) { try $0.updateInstruction(note, text: "Keep the public", in: a) }
        store.change(historyKey: note) { try $0.updateInstruction(note, text: "Keep the public API", in: a) }
        try expect(store.current!.history.count == historyCount + 1, "Typing was not coalesced")
        store.change(reason: "Delete instruction") { try $0.removeInstruction(note, from: a) }
        let recover = store.current!.history.last!
        try expect(store.current!.instructions.isEmpty && recover.instructions.first?.text == "Keep the public API",
                   "Deletion did not preserve previous instructions")
        let reloaded = try NotebookFile(directory: directory).load()
        try expect(reloaded.selectedConversation?.history.last == recover, "Recovery history was not persisted")
        store.change { book in
            book.isEnabled = false
            book.conversations[0].enabled = false
        }
        let other = store.notebook.conversations.first { $0.id == b }!
        store.restoreRevision(recover, groupID: a)
        try expect(store.current!.instructions == recover.instructions && !store.notebook.isEnabled && !store.current!.enabled,
                   "Restore changed delivery switches or lost original IDs")
        try expect(store.notebook.conversations.first { $0.id == b } == other, "Restore changed another group")
        try expect(store.current!.history.last?.instructions.isEmpty == true, "Restore did not preserve the replaced state")
        for i in 0..<30 {
            store.change { try $0.updateInstruction(note, text: "Revision \(i)", in: a) }
        }
        try expect(store.current!.history.count == 20, "History count was not bounded")
        let allText = store.current!.instructionBlock
        try expect(!allText.contains("Revision 0\n") && !allText.contains("Keep the public API"), "History leaked into the delivered note block")

        var group = Conversation(title: "Bound", host: .codex, project: "/repo", instructions: [Instruction(text: "hello")],
                                 hostSessionID: UUID().uuidString)
        let overhead = AutomaticPayload.bytes(group) - 5
        group.instructions[0].text = String(repeating: "a", count: 2000 - overhead)
        try expect(AutomaticPayload.bytes(group) == 2000, "Exact byte boundary is wrong")
        group.instructions[0].text += "中"
        try expect(AutomaticPayload.bytes(group) == 2003, "UTF-8 bytes were counted as characters")
        group.instructions[0].text = "\u{0085}\u{001C}"
        try expect(AutomaticPayload.bytes(group) == 0, "Python whitespace-only notes must be excluded")
        group.instructions[0].text = "Keep the API"
        let session = group.hostSessionID!, turn = "fixture-turn", now = Date().timeIntervalSince1970
        let runtime = directory.appendingPathComponent("snapshots-test")
        let key = AgentBridge.key(host: .codex, sessionID: session)
        let snapshotPath = runtime.appendingPathComponent("snapshots/\(key)/\(AutomaticPayload.hash(turn)).json")
        let activePath = runtime.appendingPathComponent("active/\(key).json")
        for path in [snapshotPath, activePath] { try FileManager.default.createDirectory(at: path.deletingLastPathComponent(), withIntermediateDirectories: true) }
        let context = AutomaticPayload.preview(group)
        var snapshot: [String: Any] = ["schemaVersion": 1, "host": "Codex", "sessionID": session,
                                      "conversationID": group.id.uuidString, "turnID": turn,
                                      "version": String(repeating: "0", count: 64), "context": context,
                                      "contentHash": AutomaticPayload.hash(context), "outputBytes": context.utf8.count, "createdAt": now]
        try JSONSerialization.data(withJSONObject: snapshot).write(to: snapshotPath)
        try JSONSerialization.data(withJSONObject: ["sessionID": session, "turnID": turn, "snapshot": snapshotPath.path]).write(to: activePath)
        let read = DeliveredSnapshot.read(runtime: runtime, group: group)!
        try expect(read.matches(group), "The current frozen payload was not recognized")
        group.instructions[0].text = "Pending edit"
        try expect(!read.matches(group), "Pending edits were shown as already prepared")
        snapshot["contentHash"] = "wrong"
        try JSONSerialization.data(withJSONObject: snapshot).write(to: snapshotPath)
        try expect(DeliveredSnapshot.read(runtime: runtime, group: group) == nil, "Invalid snapshot digest was accepted")
        snapshot["contentHash"] = AutomaticPayload.hash(context); snapshot["sessionID"] = "wrong-session"
        try JSONSerialization.data(withJSONObject: snapshot).write(to: snapshotPath)
        try expect(DeliveredSnapshot.read(runtime: runtime, group: group) == nil, "Another session's snapshot was accepted")
    }

    @MainActor
    private static func checkCodexFollowing(in directory: URL,
                                            expect: (@autoclosure () -> Bool, String) throws -> Void) throws {
        let bridge = AgentBridge(directory: directory)
        try bridge.prepare()
        let project = directory.deletingLastPathComponent().path
        let now = 1000.0
        let sessionA = AgentSession(host: .codex, sessionID: UUID().uuidString, projectRoot: project,
                                   title: "A", canInsertDraft: false, attached: true, updatedAt: 900)
        var sessionB = sessionA; sessionB.sessionID = UUID().uuidString
        for session in [sessionA, sessionB] {
            try JSONEncoder().encode(session).write(to: directory.appendingPathComponent("sessions/\(session.key).json"))
        }
        var unrelated = sessionA; unrelated.sessionID = UUID().uuidString; unrelated.projectRoot = project + "-other"
        try JSONEncoder().encode(unrelated).write(to: directory.appendingPathComponent("sessions/\(unrelated.key).json"))
        let sessions = CodexConversationSync.registrations(bridge: bridge, project: project, at: now)
        try expect(sessions.count == 2 && bridge.sessions(at: now).isEmpty,
                   "Idle hook registration must persist without becoming a live draft adapter; sibling projects must be excluded")
        var book = Notebook.initial()
        let generated = URL(fileURLWithPath: project).lastPathComponent + " · " + sessionA.sessionID.prefix(8)
        let a = book.attachSession(host: .codex, sessionID: sessionA.sessionID, title: generated, projectRoot: project)
        let b = book.attachSession(host: .codex, sessionID: sessionB.sessionID, title: "My alias", projectRoot: project)
        try book.addInstruction("Only A", to: a)
        try book.addInstruction("Only B", to: b)
        let before = book.conversations.map(\.instructions)
        book.conversations[1].updateHostTitle("查看项目要求 (2)")
        book.conversations[2].updateHostTitle("The real title of B")
        try expect(book.conversations[1].title == "查看项目要求 (2)" && book.conversations[2].title == "My alias"
                   && book.conversations[2].hostTitle == "The real title of B",
                   "Title sync should migrate generated IDs but preserve existing custom aliases")
        book.conversations[1].updateHostTitle("Renamed in Codex")
        try expect(book.conversations[1].title == "Renamed in Codex" && book.conversations.map(\.instructions) == before,
                   "Host rename should propagate without changing instructions")
        let encoded = try JSONEncoder().encode(book)
        let decoded = try JSONDecoder().decode(Notebook.self, from: encoded)
        try expect(decoded == book, "Host title metadata did not survive persistence")

        let first = CodexMessageActivity(schemaVersion: 1, host: "Codex", sessionID: sessionA.sessionID,
                                        event: "UserPromptSubmit", turnID: "turn-a", updatedAt: 950)
        let second = CodexMessageActivity(schemaVersion: 1, host: "Codex", sessionID: sessionB.sessionID,
                                         event: "UserPromptSubmit", turnID: "turn-b", updatedAt: 960)
        let background = CodexMessageActivity(schemaVersion: 1, host: "Codex", sessionID: sessionA.sessionID,
                                             event: "PostCompact", turnID: "turn-a", updatedAt: 970)
        let otherProject = CodexMessageActivity(schemaVersion: 1, host: "Codex", sessionID: unrelated.sessionID,
                                               event: "UserPromptSubmit", turnID: "turn-x", updatedAt: 980)
        let future = CodexMessageActivity(schemaVersion: 1, host: "Codex", sessionID: sessionA.sessionID,
                                         event: "UserPromptSubmit", turnID: "turn-future", updatedAt: 2000)
        let runtime = directory.appendingPathComponent("codex-hook")
        try FileManager.default.createDirectory(at: runtime, withIntermediateDirectories: true)
        var log = Data()
        for event in [first, second, background, otherProject, future] {
            log.append(try JSONEncoder().encode(event)); log.append(10)
        }
        log.append(Data("{partial".utf8))
        try log.write(to: runtime.appendingPathComponent("events.jsonl"))
        let latest = CodexConversationSync.latestMessage(bridge: bridge, sessions: sessions, at: now)
        try expect(latest == second, "Following accepted a background event, another project, future time or partial record")
        var follower = CodexMessageFollower()
        try expect(follower.target(for: latest, notebook: book, editing: false) == nil,
                   "Manual mode unexpectedly switched groups")
        book.followActiveConversation = true
        try expect(follower.target(for: latest, notebook: book, editing: true) == nil,
                   "Following interrupted note editing")
        try expect(follower.target(for: latest, notebook: book, editing: false) == b,
                   "A deferred message did not select its exact bound group")
        try expect(follower.target(for: latest, notebook: book, editing: false) == nil
                   && follower.target(for: first, notebook: book, editing: false) == nil,
                   "Duplicate or older activity caused a repeated switch")
        book.selectedConversationID = b
        try expect(book.deliveryBlock(for: a)?.contains("Only B") == false
                   && book.deliveryBlock(for: b)?.contains("Only A") == false,
                   "UI following mixed instructions between sessions")
        follower.reset()
        try expect(follower.target(for: latest, notebook: book, editing: false) == b,
                   "Re-enabling following did not catch up to the latest message")
    }

    @MainActor
    private static func checkConnectedDeletion(in directory: URL,
                                               expect: (@autoclosure () -> Bool, String) throws -> Void) throws {
        let store = NotebookStore(directory: directory)
        defer { store.stopBridge() }
        let now = Date().timeIntervalSince1970
        var session = AgentSession(host: .claudeCode, sessionID: "live-deletion-test", projectRoot: "/test",
                                   title: "Live session", canInsertDraft: true, attached: true, updatedAt: now)
        let sessionURL = store.bridge.directory.appendingPathComponent("sessions/\(session.key).json")
        try JSONEncoder().encode(session).write(to: sessionURL, options: .atomic)
        let id = store.change { book in
            book.attachSession(host: .claudeCode, sessionID: session.sessionID, title: session.title, projectRoot: session.projectRoot)
        }!
        store.change { try $0.addInstruction("Keep this note until explicitly deleted.", to: id) }
        store.change { try $0.removeConversation(id) }
        try expect(store.notebook.conversations.contains { $0.id == id }
                   && store.errorMessage?.contains("Disconnect") == true,
                   "Deleting a live group should explain disconnect and preserve its notes")
        session.attached = false
        try JSONEncoder().encode(session).write(to: sessionURL, options: .atomic)
        store.change { try $0.removeConversation(id) }
        try expect(!store.notebook.conversations.contains { $0.id == id },
                   "A disconnected group could not be deleted")
    }

    private static func checkBridge(in directory: URL,
                                    expect: (@autoclosure () -> Bool, String) throws -> Void) throws {
        let bridge = AgentBridge(directory: directory)
        try bridge.prepare()
        let now = 1000.0
        let session = AgentSession(host: .claudeCode, sessionID: "session-a", projectRoot: "/project",
                                   title: "Connected conversation", canInsertDraft: true, attached: true, updatedAt: now)
        func write<T: Encodable>(_ value: T, at path: String) throws {
            try JSONEncoder().encode(value).write(to: directory.appendingPathComponent(path), options: .atomic)
        }
        let sessionPath = "sessions/\(session.key).json"
        try write(session, at: sessionPath)
        try expect(bridge.sessions(at: now).count == 1 && bridge.sessions(at: now + 11).isEmpty,
                   "A stale session was accepted as connected")
        var forged = session; forged.sessionID = "session-b"
        try write(forged, at: "sessions/not-the-session-key.json")
        try expect(bridge.sessions(at: now) == [session], "A session with a mismatched filename was accepted")

        var book = Notebook.initial()
        let selectedBefore = book.selectedConversationID
        let connected = book.attachSession(host: .claudeCode, sessionID: "session-a", title: "A", projectRoot: "/project")
        let same = book.attachSession(host: .claudeCode, sessionID: "session-a", title: "Renamed", projectRoot: "/project")
        let other = book.attachSession(host: .claudeCode, sessionID: "session-b", title: "B", projectRoot: "/project")
        try expect(connected == same && connected != other && book.selectedConversationID == selectedBefore,
                   "Session attachment duplicated a group or pretended to identify the active UI conversation")
        try book.addInstruction("Keep the public API.\nDo not add dependencies.", to: connected)
        try book.addInstruction("OTHER SESSION ONLY", to: other)
        let conversation = book.conversations.first { $0.id == connected }!
        try bridge.writeState(book, at: now)
        let request = try bridge.enqueue(for: conversation, notebook: book, at: now)
        try expect(request.sessionID == "session-a" && request.conversationID == connected.uuidString
                   && !request.text.contains("OTHER SESSION ONLY") && request.expiresAt == now + 15,
                   "Insert targeted the wrong session or included another group's notes")
        let commandPath = "commands/\(session.key).json"
        let commandURL = directory.appendingPathComponent(commandPath)
        let saved = try JSONDecoder().decode(InsertRequest.self, from: Data(contentsOf: commandURL))
        try expect(saved == request, "The insert command did not preserve its exact snapshot")

        let resultPath = "results/\(request.requestID).json"
        var result = InsertResult(requestID: request.requestID, sessionID: "wrong-session", success: true,
                                  message: "Inserted", updatedAt: now + 1)
        try write(result, at: resultPath)
        try expect(bridge.result(for: request, at: now + 2) == nil, "An acknowledgement from another session was accepted")
        result.sessionID = request.sessionID; result.updatedAt = request.expiresAt + 1
        try write(result, at: resultPath)
        try expect(bridge.result(for: request, at: now + 20) == nil, "An expired insert acknowledgement was accepted")
        result.updatedAt = now + 1
        try write(result, at: resultPath)
        try expect(bridge.result(for: request, at: now + 2)?.success == true,
                   "The matching adapter acknowledgement could not be read")

        book.isEnabled = false
        try bridge.writeState(book, at: now + 2)
        let state = try JSONDecoder().decode(BridgeState.self, from: Data(contentsOf: directory.appendingPathComponent("state.json")))
        try expect(!state.enabled, "Global pause did not reach the adapter state")
        do {
            _ = try bridge.enqueue(for: conversation, notebook: book, at: now)
            throw Failure(detail: "Insert while globally paused should fail")
        } catch AgentBridge.Failure.paused { }
        bridge.cancel(request)
        try expect(!FileManager.default.fileExists(atPath: commandURL.path), "Cancelling an insert left its command queued")
        book.isEnabled = true
        do {
            _ = try bridge.enqueue(for: conversation, notebook: book, at: now + 11)
            throw Failure(detail: "Insert into a stale adapter should fail")
        } catch AgentBridge.Failure.notConnected { }
        let local = book.conversations.first { $0.id == selectedBefore }!
        try book.addInstruction("Local only", to: local.id)
        do {
            _ = try bridge.enqueue(for: book.conversations.first { $0.id == local.id }!, notebook: book, at: now)
            throw Failure(detail: "An unbound local group should not target an arbitrary agent")
        } catch AgentBridge.Failure.notConnected { }
    }
}
