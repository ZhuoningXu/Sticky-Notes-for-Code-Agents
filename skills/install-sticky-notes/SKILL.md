---
name: install-sticky-notes
description: Install, connect, or repair the macOS Sticky Notes for Code Agents prototype for Codex automatic delivery or Claude Code in Claude Desktop. Use for this project's setup, not general note taking or unrelated memory tools.
---

# Install Sticky Notes for Code Agents

Connect the chosen chat to Sticky Notes on macOS. Use the existing installation or the source at
https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents.

Configure only the hosts the user requests. Keep inspection requests read-only.
Reuse existing components and follow the host's approval requirements.
Ask only for missing choices that affect the installation.

## Establish the target

- Run the installation on the user's Mac with macOS 13+ and Swift tools 5.9+.
  Identify any missing requirements and keep OS protections enabled.
- Use the host the user named: **Codex**, **Claude Code in Claude Desktop**, or both. If it
  is unclear, ask which route. Both integrations use local clients.
- Locate an existing source checkout before cloning. Verify its origin and leave
  unrelated changes intact. Otherwise clone the source into a stable local folder
  without overwriting an existing directory. Report repository access failures;
  do not request credentials in chat or clone an unverified substitute.
- Record three distinct absolute paths: source checkout, working repository, and
  notebook data directory. Prefer existing notebook/configuration paths. A new
  installation defaults to `development/.data/native-ui-prototype` inside the
  source checkout. Use the paths on this Mac.
- For Codex, the working repository is the current user project unless specified
  otherwise. The source checkout can be elsewhere. One repository scope is
  configured at a time. A request to connect another chat does not authorize
  silently replacing an existing scope.

Read `README.md` in the checkout, then only the relevant guide below. These paths
are relative to the **source checkout**, not this skill's installed folder.
The distributed skill does not bundle the application source.

## Shared native app

Follow `docs/GETTING_STARTED.md`, sections 1–2. Check the existing app/process and
data directory before building. Use `bash development/macos/build.sh` when a build
is needed; launch the result with the chosen `--data-directory`. Keep one app
process per notebook. Do not overwrite `notebook.json`, insert test notes directly
into it, or remove existing groups. The native app owns notebook writes.

If you can only use the terminal, give the path to the built app and explain how to choose **Show note**. Check that the window opens before reporting the app as running.

## Codex automatic delivery

Read `docs/SETUP.md` sections 2–5, and the installer/doctor help as needed.

1. Locate a compatible local Codex executable and check its version and login
   status without reading credentials. `STICKY_NOTES_CODEX` is the supported
   executable override. Check Python requirements from the guide; prepare the
   pinned MCP virtual environment if needed for the smoke runner. Permanent MCP
   registration is optional and is not needed for automatic hooks.
2. Inspect existing setup with `development/integrations/codex/doctor.py`, passing
   `--project-root` and `--notebook`. Read its JSON `ok` and individual checks;
   exit code alone is insufficient. It checks local files, not current host trust,
   login, or model behavior. Reuse a matching setup and passing local
   smoke report when available.
3. If the smoke test needs to run again, use a fresh directory under `development/.runs/`
   for `development/spikes/codex_smoke.py --mode inspect`. Review that generated
   hook inventory and the fixture paths. The subsequent `--mode smoke` run uses
   isolated fixture notes and the existing Codex login's model quota. Run it only
   within the user's authorization; ask if that usage was not authorized. Run at
   most one live suite under the starter prompt's allowance. Diagnose a failure
   locally and report it rather than retrying paid runs without an allowance.
4. Preview `development/integrations/codex/install.py` with the working root,
   notebook path, and passing local report. Apply the same settings once authorized.
   Use the installer's backup, merge, and hook trust checks. Keep other hooks intact
   and leave the generated report and receipt unchanged. For an authorized scope
   change, include `--replace-existing` in both steps. Stop if isolation or trust
   checks fail.
5. Recheck the local setup. If current host configuration has not refreshed, use
   a fresh chat in the configured project. Execute `connect_current.py` **as a
   tool in the intended Codex chat**, with an absolute script path and the chosen
   `--data-directory` when needed. It must run from inside the configured scope.
   It uses that tool's `CODEX_THREAD_ID`; do not invent one, use the most recent
   thread, or bind the installer chat if the user meant a different chat.
6. Have the user select the imported group and compare **… → Delivery & history → Next
   submission → Bound session** with the helper's reported ID. Add a short test
   instruction through the app, enable global/group delivery and Automatic, then
   compare the next submission's snapshot and the agent's reply with the saved note.

In Automatic mode, send the message normally. To edit notes before sending, select the group in Sticky Notes. Sidebar clicks in Codex leave the current group selected.

## Claude Code

Read `docs/GETTING_STARTED.md` sections 3–8 and
`development/integrations/claude-code/README.md`. Use the desired local working
folder; the coding-demo preparation step is optional for installation.

1. Check whether Sticky Notes Bridge is already Added and whether its version
   matches the checkout's `.claude-plugin/plugin.json`. Do not upload duplicates.
2. If installation is needed, run `python3 scripts/package_claude_plugin.py` from
   the checkout. Use the printed ZIP path and version. Run `claude plugin validate`
   against the plugin directory when a compatible validator is available.
3. The verified installation route is **Claude Desktop → Plugins → Your plugins
   → Add → Upload plugin**. Uploading sends the bridge's source archive to the
   user's Claude workspace. If authorized GUI tools can complete it, follow their
   approval rules. Otherwise give the user the ZIP path and upload steps.
   Confirm that Claude shows the matching version as **Added**.
4. Open a fresh **Code** session so the plugin loads. If a startup message is
   needed, use a minimal READY-only prompt; it uses model quota. In that
   session run `/sticky-connect` followed by the absolute **bridge subdirectory**
   of the app's data directory. Enter the path directly in the chat without
   quotes, even when it contains spaces.
5. Check the connected label and `/sticky-status`, select the matching native
   group manually, and compare its Bound session. Add a short disposable note
   through the app. With both switches enabled, verify the requested route: for manual mode, click Insert and inspect the **unsent** draft; for automatic mode, run `/sticky-auto on` and check the next authorized submission without Insert. Preserve any existing draft. Model-response checks use quota and must fit the user's authorization.

Claude starts in manual mode on each connection. Use Insert, review the draft,
then Send. Enable automatic delivery only on request. Use `/sticky-auto off` to
return to manual mode. The native mode picker controls Codex. The global and
group switches apply to both hosts.

For an authorized automatic demo, follow `docs/CLAUDE_AUTOMATIC.md`. Check the
first reply, edit one note, then check the next reply without using Insert or
repeating the rule in the task. See `results/claude-automatic/README.md` for
an example.

## Confirm the connection

Report the client, paths, connection command, and matching group ID. State which steps you verified and what remains. For Codex, check the snapshot. For Claude Code, check the draft after Insert or the delivery status if the user requested Automatic. If you sent an authorized test message, report how the reply compared with the note.

Keep test markers in a separate test group and remove/pause them through the app
when finished, as authorized. Do not erase earlier conversation history. Follow
`docs/SETUP.md` for disable/removal if requested; do not remove other integrations.

For optional MCP, use `docs/SETUP.md` section 6 only when requested, check for an
existing entry, and keep notebook paths aligned. MCP provides on-demand reads. The client hooks handle automatic delivery.
