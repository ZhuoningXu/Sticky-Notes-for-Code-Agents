import SwiftUI

struct ConnectionSetupView: View {
    @ObservedObject var store: NotebookStore

    var body: some View {
        Form {
            Section(store.tr("1. Choose your working repository", "1. 选择工作仓库")) {
                Text(store.setupProject).font(.caption.monospaced()).textSelection(.enabled)
                Button(store.tr("Choose repository…", "选择仓库…")) { store.chooseSetupProject() }
                    .disabled(store.checkingSetup)
                Text(store.tr("One repository scope at a time. Subdirectories are included. Choosing a folder does not install hooks or change existing bindings.",
                              "每次配置一个仓库范围，包含子目录。选择目录本身不会安装 hooks，也不会修改现有绑定。"))
                    .font(.caption).foregroundStyle(.secondary)
            }
            Section(store.tr("2. Check the connection", "2. 检查连接")) {
                Button(store.checkingSetup ? store.tr("Checking…", "正在检查…") : store.tr("Check local setup", "检查本地配置")) { store.checkSetup() }
                    .disabled(store.checkingSetup)
                if !store.setupStatus.isEmpty { Text(store.setupStatus).font(.caption).textSelection(.enabled) }
                DisclosureGroup(store.tr("Install or change repository", "安装或切换仓库配置")) {
                    Text(store.tr("First complete the basic smoke check in docs/SETUP.md. Copy and run the review command in Terminal. Inspect its scope and changes, then run the install command. These commands replace only this checkout's handlers and retain other hooks.",
                                  "先完成 docs/SETUP.md 中的基本连通检查。在终端运行预览命令，检查范围和变更后再运行安装命令。只替换本插件的处理项，保留其他 hooks。"))
                        .font(.caption)
                    Button(store.tr("Copy review command", "复制预览命令")) { store.copyCommand(store.setupCommand()) }
                    Button(store.tr("Copy install command", "复制安装命令")) { store.copyCommand(store.setupCommand(apply: true)) }
                    Text(store.tr("A source or data-directory move requires reviewing installation paths again.", "移动源码或数据目录后，需要重新检查安装路径。"))
                        .font(.caption).foregroundStyle(.secondary)
                }
            }
            Section(store.tr("3. Connect the intended Codex chat", "3. 连接目标 Codex 对话")) {
                Text(store.tr("Open a Codex chat in the configured repository. Ask that chat to run the copied command as a tool. Keep Sticky Notes open, then select the newly registered group by title.",
                              "在配置的仓库中打开 Codex 对话，让该对话通过工具执行复制的命令。保持便签打开，然后按标题选择新注册的分组。"))
                    .font(.caption)
                Button(store.tr("Copy chat connection command", "复制对话连接命令")) { store.copyCommand(store.connectionCommand) }
                Text(store.tr("This uses the invoking chat's real ID. It does not guess the sidebar selection or send notes to a model.",
                              "命令使用执行它的对话的真实 ID，不猜测侧栏选择，也不会向模型发送便签。"))
                    .font(.caption).foregroundStyle(.secondary)
            }
        }.formStyle(.grouped)
    }
}

struct NoteDetailsView: View {
    @ObservedObject var store: NotebookStore
    let groupID: UUID
    @Environment(\.dismiss) private var dismiss
    private var group: Conversation? { store.notebook.conversations.first { $0.id == groupID } }

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                Text(store.tr("Delivery & history", "递交详情与历史")).font(.title2.bold())
                Spacer()
                Button(store.tr("Done", "完成")) { dismiss() }.keyboardShortcut(.cancelAction)
            }
            if let group {
                Text(group.title).font(.headline)
                ScrollView {
                    VStack(alignment: .leading, spacing: 16) {
                        GroupBox(store.tr("Next submission", "下一次提交")) {
                            VStack(alignment: .leading, spacing: 8) {
                                Text(group.hostSessionID.map { store.tr("Bound session: ", "绑定会话：") + $0 }
                                     ?? store.tr("Local group · Not bound to an agent", "本地分组 · 尚未绑定 agent"))
                                    .font(.caption.monospaced()).textSelection(.enabled)
                                Text("\(AutomaticPayload.bytes(group)) / 2,000 UTF-8 " + store.tr("bytes, including the wrapper", "字节，包含包装文本"))
                                    .foregroundStyle(AutomaticPayload.bytes(group) > 2000 ? Color.red : .primary)
                                Text(store.tr("Preview of saved notes. The zero hash is a placeholder. Automatic still requires setup, a matching session and both switches on. Changes apply on the next user submission.",
                                              "已保存便签的预览，零值哈希仅为占位。自动递交仍需配置、正确绑定及两个开关开启；修改在下次用户提交时生效。"))
                                    .font(.caption).foregroundStyle(.secondary)
                                Text(AutomaticPayload.preview(group).isEmpty ? store.tr("No active instructions", "没有指令") : AutomaticPayload.preview(group))
                                    .font(.caption.monospaced()).textSelection(.enabled).frame(maxWidth: .infinity, alignment: .leading)
                            }.padding(6)
                        }
                        GroupBox(store.tr("Last prepared turn snapshot", "最近准备的轮次快照")) {
                            VStack(alignment: .leading, spacing: 8) {
                                if let snapshot = DeliveredSnapshot.read(runtime: store.bridge.directory.appendingPathComponent("codex-hook"), group: group) {
                                    Text(Date(timeIntervalSince1970: snapshot.createdAt), style: .date)
                                    Text(Date(timeIntervalSince1970: snapshot.createdAt), style: .time)
                                    Text(store.tr("Version: ", "版本：") + String(snapshot.version.prefix(16))).font(.caption.monospaced())
                                    Text(snapshot.matches(group) ? store.tr("Matches saved notes", "与已保存便签一致")
                                         : store.tr("Saved notes differ; changes wait for your next submission", "已保存便签已变化，等待下次提交"))
                                    Text(snapshot.context).font(.caption.monospaced()).textSelection(.enabled)
                                } else { Text(store.tr("No active snapshot recorded for this group.", "此分组暂无有效轮次快照。")) }
                                if groupID == store.current?.id {
                                    Text(store.codexHookEventDescription).font(.caption)
                                    if let event = store.currentCodexHookEvent {
                                        Text(Date(timeIntervalSince1970: event.updatedAt), style: .time).font(.caption)
                                    }
                                }
                                Text(store.tr("Hook output records preparation for the host, not proof that a model followed the notes. Previous context cannot be erased here.",
                                              "此记录表示为宿主准备过上下文，不代表模型已遵守。这里不能清除已有的聊天上下文。"))
                                    .font(.caption).foregroundStyle(.secondary)
                            }.padding(6).frame(maxWidth: .infinity, alignment: .leading)
                        }
                        GroupBox(store.tr("Recover previous notes", "恢复历史便签")) {
                            VStack(alignment: .leading, spacing: 10) {
                                Text(store.tr("Up to 20 snapshots / 256 KiB per group. Continuous typing is grouped until a two-second pause. Restore changes only this group's instructions and saves the current notes in history.",
                                              "每组最多保留 20 份快照、256 KiB。连续输入在停顿两秒前合并记录。恢复只更改此组的指令，并将当前内容留在历史中。"))
                                    .font(.caption).foregroundStyle(.secondary)
                                if group.history.isEmpty { Text(store.tr("No previous edits yet.", "暂无历史修改。")) }
                                ForEach(group.history.reversed()) { revision in
                                    DisclosureGroup {
                                        Text(revision.instructions.map(\.text).joined(separator: "\n\n"))
                                            .font(.caption).textSelection(.enabled)
                                        Button(store.tr("Restore these notes", "恢复这份便签")) {
                                            store.restoreRevision(revision, groupID: group.id)
                                        }.disabled(!store.canEdit || !store.isSaved)
                                    } label: {
                                        VStack(alignment: .leading, spacing: 3) {
                                            Text(revision.reason + " · \(revision.instructions.count) " + store.tr("items before change", "条原指令"))
                                            Text(Date(timeIntervalSince1970: revision.savedAt), style: .time).font(.caption)
                                        }
                                    }
                                }
                            }.padding(6).frame(maxWidth: .infinity, alignment: .leading)
                        }
                    }
                }
            } else { Text(store.tr("This group no longer exists.", "此分组已不存在。")) }
        }.padding(20).frame(width: 560, height: 560)
    }
}
