# Ask your agent to install Sticky Notes

Use a local coding agent on your Mac to carry out setup. Start with one of the
prompts below; no skill installation is required for this route. The agent reads
the maintained [installation skill](../skills/install-sticky-notes/SKILL.md) and
the existing setup guides, then uses the project's installers and checks.

The native app needs macOS 13+ and Swift tools 5.9+. Codex automatic delivery also
needs the Python/Codex environment in [SETUP.md](SETUP.md); Claude needs a compatible
Desktop Code client with plugin support. Repository access may be required.
Existing model accounts and quotas are still needed for live checks. A prompt or
skill cannot add missing client capabilities or install on your Mac from a remote
cloud sandbox.

## Copy a prompt: Codex automatic delivery

Run this in a local Codex chat opened in the repository where you want automatic
notes. The prompt authorizes one documented live smoke suite using the existing
Codex login. If you only want preparation without model calls, replace that sentence
with “Do not run live model checks; report the remaining verification step.”

```text
Install Sticky Notes for Code Agents on this Mac for Codex automatic delivery in my current working repository.

Source: https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents

Reuse an existing checkout if available; otherwise clone it into a stable local directory. Read skills/install-sticky-notes/SKILL.md in that checkout and follow the Codex route in docs/SETUP.md. Keep the source checkout, my working repository, and the notebook data directory distinct. If there is no current working repository, ask me which folder to use.

Check existing setup first and preserve my notes, unrelated hooks, and other configuration. Build/open the app as needed, review the installer dry run, and apply the scoped configuration within this request and your tool permissions. You may run the documented live smoke suite once with my existing Codex login if matching evidence is missing; tell me before running it because it uses model quota. Do not register permanent MCP unless I ask.

Connect this exact chat only if it is inside the selected scope. Give me the matching session ID, the note-group selection steps, and the Automatic switches. Separate what you verified from any GUI or user-message checks I still need to perform. If something is blocked, finish the independent preparation and give the exact remaining action. Do not report success just because files were generated.
```

Expected outcome: the app is available, the scoped hooks are configured/trusted
with valid local evidence, the intended chat can be bound, and the user can verify
automatic delivery on its next submission. If live checks are declined or fail,
report that Automatic setup is incomplete; do not manufacture an installation receipt.

## Copy a prompt: Claude Desktop Code Insert

Run this in a local agent with access to the Mac. It may prepare the Claude setup
even if the installer agent is Codex. Binding must still happen inside the intended
Claude **Code** session, and GUI installation may require the user to act.

```text
Install Sticky Notes for Code Agents on this Mac for Claude Desktop Code. I want the Insert-into-draft workflow.

Source: https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents

Reuse an existing checkout if available; otherwise clone it into a stable local directory. Read skills/install-sticky-notes/SKILL.md in that checkout and follow the Claude route in docs/GETTING_STARTED.md. Preserve existing notes and reuse a compatible installed Sticky Notes Bridge rather than adding a duplicate. Build/open the native app and package the bridge if needed. Do not install Codex hooks or permanent MCP for this request.

I want the bridge added to my Claude Desktop workspace. If your permitted GUI tools can do the upload, follow their approval requirements; otherwise finish preparing the ZIP and give me its exact path plus Plugins → Your plugins → Add → Upload plugin. Do not claim it is installed until that stage is confirmed.

Give me the exact /sticky-connect command for this Mac, to run in a fresh local Code session. Explain how to compare /sticky-status with the note group's Bound session, then verify Insert in an unsent draft. Leave Send to me. Report which stages you actually verified and any manual action still needed. Explain that this requested manual mode needs Insert before each message that should carry the current notes. Mention the separate opt-in /sticky-auto on path and its verification limits.
```

Expected outcome: the native app and Claude bridge are ready, the intended Code
session is explicitly connected, and Insert can append a current note block to
that session's unsent draft. Preparing the ZIP is only one stage. Send and a model
response are separate checks.

## Copy a prompt: Claude Desktop Code Automatic

Use this version if you want to send normally without Insert. It explicitly
includes a small real-message check, which uses your model account quota.

```text
Install Sticky Notes for Code Agents on this Mac for Claude Desktop Code automatic delivery, without clicking Insert for each message.

Source: https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents

Reuse the existing checkout, notebook, and compatible configuration. Read skills/install-sticky-notes/SKILL.md, docs/GETTING_STARTED.md, and docs/CLAUDE_AUTOMATIC.md. Build/open the native app if needed and install Sticky Notes Bridge from this checkout if needed. I want it uploaded to my Claude Desktop workspace. Confirm the installed package matches the checkout and is marked Added. Preserve existing notes, avoid duplicate plugins, and do not install Codex hooks or permanent MCP for this request.

Use a fresh local Code session and a separate demo note group. I authorize the three short writing requests in the article demo: connect and add four notes first, run the baseline with the native global switch OFF, turn that same switch ON and repeat the task, then send a new task after editing only the ending-marker note. A minimal READY-only startup message is allowed if the fresh Code session needs it before plugin commands load. Enter the notes through the native app. Compare /sticky-status with the group's Bound session, keep the group enabled, and run /sticky-auto on. Use only the native global switch to change from the OFF baseline to the ON run. Both note-bearing requests must be sent without Insert or copying the rules into the task.

Verify the actual outputs and /sticky-status after the runs. Do not treat local tests, a generated ZIP, Automatic ON, or context_accepted alone as proof that the model followed the notes. If GUI access fails, finish independent setup and tell me the exact remaining step. Leave the demo group available and report which stages actually passed.
```

The [recorded Desktop result](../results/claude-automatic/README.md) supports automatic delivery and saved edits. Its baseline was taken before connection; the installing agent should run and record the requested OFF → ON procedure on the target Mac.

## Optional: keep the installation skill in your agent

The portable skill folder is [`skills/install-sticky-notes/`](../skills/install-sticky-notes/).
It contains `SKILL.md` and optional Codex UI metadata in `agents/openai.yaml`.
Keeping this folder lets an agent reuse the setup procedure for a later repair or
another authorized installation. It is not necessary just to use the prompts above.

Use the agent's supported skill installer, or copy the complete folder to a local
skill directory. Inspect an existing same-named folder first instead of merging or
overwriting another installation. Do not install duplicate copies in several scopes.

| Agent | Personal skill location | Invocation after the skill is available |
| --- | --- | --- |
| Codex | `~/.agents/skills/install-sticky-notes/` in the current documented local layout; some installed skill-installer versions use `$CODEX_HOME/skills` instead | `$install-sticky-notes Set up Sticky Notes for Codex in my current working repository.` |
| Claude Code | `~/.claude/skills/install-sticky-notes/` | `/install-sticky-notes Set up Sticky Notes for Claude Desktop Code on this Mac.` |

Use your client's supported location/installer and verify the skill appears.
If it does not refresh, start a fresh session; reading the repository's `SKILL.md`
directly through the starter prompt remains a fallback. Installing this skill
alone does **not** install the native application or the runtime bridge.
The discovery paths above follow the [Codex skill guide](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
and [Claude Code skill guide](https://code.claude.com/docs/en/skills#choose-where-skills-load).

With Codex's built-in skill installer, you can ask:

```text
Use the skill installer to install the skill folder at:
https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents/tree/main/skills/install-sticky-notes
Check for an existing installation first and tell me how to invoke it. This request installs the guidance skill only; do not change my runtime hooks or Claude plugins yet.
```

Then invoke the skill with the chosen host and working directory. If required,
include the same one-suite model-usage allowance as in the Codex starter prompt.

## Make a ZIP to share

From the source repository root:

```sh
python3 scripts/package_install_skill.py
```

The command prints its path, file list, size and SHA-256. The default output is:

```text
development/.runs/install-sticky-notes-skill.zip
```

The archive contains only:

```text
install-sticky-notes/
  SKILL.md
  agents/openai.yaml
```

Extract it into the appropriate skill directory so `SKILL.md` is directly inside
`install-sticky-notes/`. The skill will locate or clone the source repository when
used; the ZIP contains no app, runtime plugin, notebook, account data or credentials.

**Do not confuse the two ZIP files:**

| Archive | Purpose |
| --- | --- |
| `install-sticky-notes-skill.zip` | Instructions for an agent to perform setup. Place in its supported skill directory; this is not the Claude bridge upload. |
| `sticky-notes-bridge.zip` | Runtime Claude Mods plugin, made by `scripts/package_claude_plugin.py`. Upload through Claude Plugins. |

The packager generates an instruction bundle, not a signed macOS installer or a
marketplace listing. Extracting it does not run installation commands.

## What the agent should report

Ask for the actual source path, notebook data path, working scope, target host,
and separate status for app build/launch, adapter installation, chat binding,
note delivery, and any model-response check. A remaining manual upload or group
selection should be stated explicitly. A local setup check cannot certify host
trust or model behavior, and a packed plugin cannot certify an installed one.

Connecting does not force the note window to select the imported group. Users
still match the session ID and select it manually. Codex then uses **Automatic**;
Claude uses **Insert → inspect → Send** by default, or an explicit `/sticky-auto on` opt-in after connection. See [automatic delivery](CLAUDE_AUTOMATIC.md) for verification limits. MCP list/read access is a separate option.

This installation skill has structural/package checks, but has not yet been
forward-tested through a complete installation on a clean second Mac. The existing
application's [verification record](ENGINEERING_CHECKS.md)
describes the tested runtime paths. Report new-machine outcomes as new evidence.
