# Verification status

This page distinguishes implementation, local tests, and live-host evidence. A fresh clone has no installed integration or local evidence receipt. Follow [SETUP.md](../../docs/SETUP.md).

## December 3, 2026 update

The [Codex coding pilot](../../results/delivery-pilot/README.md) passed through the
app-server API. The [Claude Desktop rehearsal](../../results/claude-demo/README.md)
then completed real native Insert, code changes and seven passing tests, updated
notes, pause/resume, history recovery, duplicate protection and OS Copy/Paste.
These are separate delivery paths: Codex automatic hooks versus Claude explicit
draft insertion. The earlier fixture checks below retain their original scope.

## November 15, 2026 update

The four live fixture checks passed again with Codex `0.169.0-alpha.11.1` and resolved
model `gpt-6-astra`, low requested effort. The run verified isolation from other hooks
before starting model turns. See [shareable live evidence](../../results/live-smoke/README.md)
and the [local delivery evaluation](../../results/engineering/README.md). These do not
establish native UI click-through, a successful coding demo, or compaction recovery.

## Live evidence recorded during development

The original Codex checks ran in October 2026 using CLI `0.162.0-alpha.17.2` with an existing ChatGPT login. These results are historical observations, not a claim of compatibility with every current release.

| Check | Observed result |
| --- | --- |
| Initial hook delivery | A temporary Codex thread returned a random code present only in its bound note fixture. |
| Updated notes | The next turn returned the new code. |
| Global pause | A fresh thread with notes disabled returned the no-code answer. This does not test erasing earlier context. |
| MCP read | Codex invoked the fixture tools and returned a code available through those reads. |
| Real notebook connection | The installed MCP server listed native groups and read an explicit group successfully. |
| Native UI | Editor, language, pause, settings, and installation receipt controls were inspected. |
| Title sync and message follow | The native window displayed the actual host title. Manual selection disabled following; re-enabling returned to the group matching the last user message. |

The smoke runner writes `development/.runs/codex-smoke/report.json` locally. It records answers, runtime events, adapter hashes, and verification time. That file, test chats, notebook contents, and config backups are not distributed. Reproduce evidence for your own installation.

## Local coverage

The local suites cover these behaviors without model calls:

| Suite | Coverage |
| --- | --- |
| Swift self-checks | Editing, isolation, persistence/migration, pause controls, binding, draft acknowledgements, title aliases, message-follow selection. |
| Codex Python | Immutable snapshots, compaction restore, exact session matching, scope, subagent isolation, malformed/oversized state, title lookup. |
| MCP Python | Reader validation and real local SDK stdio handshake/tool calls. |
| Claude Node | Explicit connection, correct draft target, append/deduplication, replay, gates, expiry, disconnect using a mocked host. |
| UI probe Python/Node | Local stdio resources, diagnostic filtering, capability gates, and preservation of `send:false` on a fake bridge. |

Run `bash scripts/check.sh --all` after preparing dependencies. Check the output for the actual results; tests are not evidence of features they do not exercise.

## Still unverified or unavailable

- **Real compaction recovery:** restoration is implemented and unit-tested. A real note-bearing compaction/continuation has not been validated. This experiment is deferred from the current engineering milestone.
- **Codex native Insert:** not connected. The separate probe still needs a real host capability/draft/no-turn check.
- **Claude Code:** Desktop draft insertion is verified with v0.2.0. Bridge 0.3.0 automatic context is also [verified in Desktop](../../results/claude-automatic/README.md), including a saved note edit on the next message. Terminal/VS Code composers remain unverified. Claude Code itself has context hooks, as explained in the [adapter README](../integrations/claude-code/README.md#insert-and-automatic).
- **Sidebar following:** unavailable. Submission-driven following cannot identify a chat before sending.
- **Repository scope:** choosing an external working repository is supported by the installer, connection helper and native setup controls, with isolated local tests. A fresh live host run against that new scope is still required on the target machine. Projectless and out-of-scope chats are ignored.
- **Research effectiveness:** no repository-task experiment has established a memory benefit.

The computer-use interface used during development denied access to Codex itself; no alternate UI automation was used to bypass that restriction. This limited desktop validation, not the independent app-server and MCP checks.

## References

- [Codex hook contract](https://learn.chatgpt.com/docs/hooks)
- [Codex app-server](https://learn.chatgpt.com/docs/app-server)
- [Plugin extensions](https://developers.openai.com/plugins/build/extensions)
- [Hook implementation](../integrations/codex/README.md)
- [MCP implementation](../integrations/codex-mcp/README.md)
- [Draft probe](../integrations/codex-ui-probe/README.md)
