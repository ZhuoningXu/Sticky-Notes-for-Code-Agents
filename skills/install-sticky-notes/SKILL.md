---
name: install-sticky-notes
description: Install, connect, or repair the macOS Sticky Notes for Code Agents prototype for Codex automatic delivery or Claude Desktop Code Insert/automatic delivery. Use for this project's setup, not general note taking or unrelated memory tools.
---

# Install Sticky Notes for Code Agents

Get the requested host from an existing installation or a source checkout to a
working, explicitly bound conversation. The source is
https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents.

This skill is installation guidance. Loading it does not install the native app,
agent adapters, or MCP, and is not authorization to configure an unrequested host.
For an inspection-only request, keep the work read-only. Otherwise carry out the
authorized setup, reusing existing components and respecting the host's approval
requirements. Ask only for missing choices that affect the installation.

## Establish the target

- Confirm the execution environment is the user's local Mac, not a cloud sandbox
  or a different computer. The native app needs macOS 13+ and Swift tools 5.9+.
  If unavailable, explain the missing requirement; do not pretend a remote build
  installed a local app or disable OS protections to make it launch.
- Use the host the user named: **Codex**, **Claude Desktop Code**, or both. If it
  is unclear, ask which route. Plain ChatGPT/Claude web chat is not a local host.
- Locate an existing source checkout before cloning. Verify its origin and leave
  unrelated changes intact. Otherwise clone the source into a stable local folder
  without overwriting an existing directory. Report repository access failures;
  do not request credentials in chat or clone an unverified substitute.
- Record three distinct absolute paths: source checkout, working repository, and
  notebook data directory. Prefer existing notebook/configuration paths. A new
  installation defaults to `development/.data/native-ui-prototype` inside the
  source checkout. Derive paths on this Mac; never copy the authors' home paths.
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

If GUI control is unavailable, finish terminal preparation and give the exact app
path and remaining **Show note** action. Report the app as built, not visibly
running, until its state has been confirmed.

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
   login, or model behavior. Reuse a matching setup and source-matching local
   smoke evidence instead of reinstalling or spending quota again unnecessarily.
3. If new evidence is required, use a fresh directory under `development/.runs/`
   for `development/spikes/codex_smoke.py --mode inspect`. Review that generated
   hook inventory and the fixture paths. The subsequent `--mode smoke` run uses
   isolated fixture notes and the existing Codex login's model quota. Run it only
   within the user's authorization; ask if that usage was not authorized. Run at
   most one live suite under the starter prompt's allowance. Diagnose a failure
   locally and report it rather than retrying paid runs without an allowance.
4. Use `development/integrations/codex/install.py` with the actual working root,
   actual notebook path, and passing local report. Review its dry run, then apply
   the same configuration within the authorized install. Use its merge, backup,
   and exact-definition trust procedure; never replace the entire hooks/config
   files or hand-edit a smoke report or installation receipt. For an authorized
   scope change, use `--replace-existing` in both preview and apply as documented.
   Stop if source hashes, isolation, or trust checks fail.
5. Recheck the local setup. If current host configuration has not refreshed, use
   a fresh chat in the configured project. Execute `connect_current.py` **as a
   tool in the intended Codex chat**, with an absolute script path and the actual
   `--data-directory` when needed. It must run from inside the configured scope.
   It uses that tool's `CODEX_THREAD_ID`; do not invent one, use the most recent
   thread, or bind the installer chat if the user meant a different chat.
6. Have the user select the imported group and compare **… → Delivery & history → Next
   submission → Bound session** with the helper's reported ID. Add a short test
   instruction through the app, enable global/group delivery and Automatic, then
   verify the next submission and its current snapshot. This user-facing check is
   distinct from the fixture suite; if not performed, label it pending. An exact
   prepared snapshot and a model following it are different observations.

No Insert click is needed in this route. Connection does not force native group
selection, and switching the sidebar does not select notes before submission.

## Claude Desktop Code

Read `docs/GETTING_STARTED.md` sections 3–8 and
`development/integrations/claude-code/README.md`. Use the desired local working
folder; the coding-demo preparation step is optional for installation.

1. Check whether Sticky Notes Bridge is already Added and whether its version
   matches the checkout's `.claude-plugin/plugin.json`. Do not upload duplicates.
2. If installation is needed, run `python3 scripts/package_claude_plugin.py` from
   the checkout. Use the printed ZIP path/version. This archive contains plugin
   source, not user notes or the installation skill. Run `claude plugin validate`
   against the plugin directory when a compatible validator is available; a
   successful package or validation is not evidence of UI installation.
3. The verified installation route is **Claude Desktop → Plugins → Your plugins
   → Add → Upload plugin**. Uploading sends the bridge's source archive to the
   user's Claude workspace. If authorized GUI tools can complete it, follow their
   approval rules. Otherwise give the exact ZIP path and these clicks, wait for
   the user to add it, and resume. Do not substitute an unverified settings edit
   or claim an installation that was only packaged.
4. Open a fresh **Code** session so the plugin loads. If a startup message is
   needed, use a minimal READY-only prompt; it uses model quota. In that exact
   session run `/sticky-connect` followed by the absolute **bridge subdirectory**
   of the app's data directory. Spaces are supported; do not wrap this slash
   command argument in literal quotes. This is not a Terminal command.
5. Check the connected label and `/sticky-status`, select the matching native
   group manually, and compare its Bound session. Add a short disposable note
   through the app. With both switches enabled, verify the requested route: for manual mode, click Insert and inspect the actual **unsent** draft; for automatic mode, run `/sticky-auto on` and check the next authorized submission without Insert. Preserve any existing draft. Model-response checks use quota and must fit the user's authorization.

The default Claude route requires Insert before each message that should carry notes, then user review
and Send. For automatic delivery use per-session `/sticky-auto on|off`; read
`docs/CLAUDE_AUTOMATIC.md` if the user requests it. Do not enable it for an
Insert-only request. Its runtime checks are not a live Desktop model test. The
native delivery-mode picker still controls Codex only. Reconnect resets Claude
Automatic to off; global/group pause applies to both hosts.
Repository evidence covers Desktop Code Insert and the automatic article
demo, including a saved edit on the next message. See
`results/claude-automatic/README.md`. This is not proof of a fresh installation on
this Mac, ordinary web Chat, terminal/VS Code support, or universal model compliance.
For an authorized automatic demo, verify both an initial note-bearing response and
a response after editing the note, without Insert or repeating the rule in the task.

## Finish with a usable handoff

Report the host, source/data/working paths, verified stages, and remaining actions.
Distinguish **built**, **installed/configured**, **chat bound**, **notes delivered**,
and **model response checked**. Give the exact connection command for this Mac and
the matching group/ID when known. Explain the relevant next-message action:
Codex submits normally in Automatic; Claude uses Insert, review, Send by default,
or submits normally after an explicitly requested `/sticky-auto on`. Distinguish
mode activation, prepared/accepted context, and an observed model response.

Keep test markers in a separate test group and remove/pause them through the app
when finished, as authorized. Do not erase earlier conversation history. Follow
`docs/SETUP.md` for disable/removal if requested; do not remove other integrations.

For optional MCP, use `docs/SETUP.md` section 6 only when requested, check for an
existing entry, and keep notebook paths aligned. MCP exposes list/read tools; it
does not bind the caller or force a read on every turn.
