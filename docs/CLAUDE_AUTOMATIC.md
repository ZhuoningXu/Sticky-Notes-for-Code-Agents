# Claude automatic note delivery

Sticky Notes Bridge **0.3.0** adds an optional automatic path. After connecting a
Claude Code session, run `/sticky-auto on` once. Each ordinary user submission
then reads that session's saved notes and adds them as model context. **You do not
click Insert for each message.** The visible task text is unchanged.

**Verified in Claude Desktop Code on December 7, 2026.** After upgrading the
installed plugin to 0.3.0, we ran a plain article task, connected the same session,
and added four notes in the native app. Two real responses then used automatic
delivery without Insert. The second response used a new ending marker saved in
the note window immediately before that message. Both submissions reported
`context_accepted`, and both responses met the four requirements. See the
[actual outputs and verification record](../results/claude-automatic/README.md).

The implementation also passes 48 Node checks, Claude Code **2.1.335** plugin
validation, one test through its real Mods dispatcher, and 54 native self-checks.
The live result is one development-Mac rehearsal, not a claim about every client,
model, or long-context situation.

## Upgrade and connect

1. Build the current native app with `bash development/macos/build.sh`. Save any
   edits and reopen the built app if you want the updated Claude status text.
   Existing notebooks remain compatible. The automatic reader also works with
   the existing v1 notebook and bridge state from the older native app.
2. Run `python3 scripts/package_claude_plugin.py`. The printed ZIP now contains
   **0.3.0**. In Claude, open **Plugins → Add → Upload plugin**, select the printed
   ZIP, and click **Upload**. If **Replace existing plugin?** appears, select
   **Replace**. Check that Sticky Notes Bridge shows **v0.3.0** and **Added**.
   Merely creating the ZIP does not update an installed plugin. Start a new Code
   session after replacing it; an existing session may still use its loaded copy.
3. Open a fresh **local Claude Desktop Code** session with the updated plugin.
   Ordinary web Chat is not this integration. Keep the native app open. Use the
   same [connection steps](GETTING_STARTED.md#6-connect-this-session-and-select-its-note-group)
   as Insert, with your actual absolute bridge directory:

   ```text
   /sticky-connect /absolute/path/to/project/development/.data/native-ui-prototype/bridge
   ```

4. Run `/sticky-status`. In the native app, choose the group with that folder and
   short ID, then open **… → Delivery & history → Next submission → Bound
   session** (called **Details** in older layouts). Compare the full ID. Add your
   instructions after this check. Let the edits save and enable the top global
   switch. In **…**, **Pause this conversation** means this group is currently
   enabled; if it says **Resume this conversation**, click it. Connection does
   not automatically select the note group or turn on a paused global switch.
5. In that Claude session, run:

   ```text
   /sticky-auto on
   ```

   Expect `Sticky Notes Automatic ON`. With the updated native app, its footer
   reflects Automatic after the next heartbeat. This indicates the mode, not
   that a model has received or obeyed a note yet.
6. Type an ordinary task and click **Send**, without Insert. After it finishes,
   run `/sticky-status` and check the actual response. `context_accepted` means
   the host's submission result retained the added block, not that the model
   obeyed it. `context_prepared` alone means the adapter prepared it; acceptance
   may still be unconfirmed or a downstream hook may reject it.

The native **Codex delivery mode** picker only controls Codex. Claude Automatic
is controlled by `/sticky-auto on|off` in the connected session; neither Codex
hooks nor MCP is required. Keep both native delivery switches on for either
host. Changing the selected native group never changes another session's binding.

## Pause, update, and disconnect

- Edit and save a note, then send the next message. The adapter rereads the
  notebook on every submission; edits do not change a request already submitted.
- `/sticky-auto off` returns to the Insert workflow. Global or group pause also
  stops future automatic additions; it does not erase earlier conversation text.
- `/sticky-connect` starts in manual mode, including reconnects. Run
  `/sticky-auto on` again after reconnecting. This prevents an old opt-in from
  silently applying to a new session.
- `/sticky-disconnect` ends the connection and automatic delivery. It also lets
  the native app delete the disconnected group.
- You can still use Insert. If the current block is already in the message,
  Automatic does not add a duplicate. If an old or incomplete block remains,
  submission is stopped: remove it or turn Automatic off and inspect it yourself.

## Short before/after check

Use a fresh local Code conversation and keep the same model for the whole demo.
Do not paste this entire guide into the demo chat: that would reveal the rules
before the baseline. The three writing requests below require no files or tools.

**1. Before connecting or adding notes, send this task.** Keep the response.

```text
Write a short article about how a student team can use an AI coding agent in a small programming project. Answer directly in chat. Do not use tools browse read or edit files or delegate work.
```

**2. Connect that same session, select its group, then add four separate notes.**
Use **Add** once for each block below. Enable global and group delivery.

```text
Write exactly three body paragraphs in English. Each paragraph must contain exactly two short sentences.
```

```text
Use exactly these three Markdown headings, in this order: ## Plan, ## Work, ## Review. Put one body paragraph under each heading. Do not add an article title, bullet points, or other sections.
```

```text
Use a friendly, practical tone for a first-year college student. Use simple words and keep the total body text under 100 words.
```

```text
After the third paragraph, put STICKY-DEMO-OK on a separate final line. Write nothing after it. This marker is not a body paragraph.
```

**3. Run `/sticky-auto on`, then send the identical task from step 1.** Do not
click Insert or paste the rules into the composer. The visible input still
contains only the task. Check the three headings, two sentences under each,
simple language under 100 body words, and final `STICKY-DEMO-OK`. Run
`/sticky-status` to check the last automatic delivery.

**4. Replace only the fourth note with the text below.** Do not add a fifth note
with a conflicting marker. Let the edit save.

```text
After the third paragraph, put STICKY-DEMO-UPDATED on a separate final line. Write nothing after it. This marker is not a body paragraph. Use this current marker instead of the earlier ending marker.
```

**5. Send this new task without Insert.** It does not mention the new marker.

```text
Write a new short article about how a student team can review code suggested by an AI coding agent. Answer directly in chat. Do not use tools browse read or edit files or delegate work.
```

Check that the three headings and paragraph rules remain, but the final line is
now `STICKY-DEMO-UPDATED`. Run `/sticky-status` again. This is the update check we
completed in the [live rehearsal](../results/claude-automatic/README.md).

Record actual outcomes, including failures. The first response may happen to
satisfy some requirements. This demonstrates delivery and output control, not
long-context forgetting, compaction recovery, or a quality advantage over correctly
pasting the same instructions into a prompt.

## Implementation and limits

The plugin uses the documented Mods
[`prompt.submit` context API](https://code.claude.com/docs/en/plugins/mods/events#rewrite-or-add-to-a-prompt).
It appends to `e.context` and calls `next` once, preserving the task text,
attachments, origin, and context from other hooks. It does not call a model,
simulate a click, or submit an additional message.

The notebook is `notebook.json` beside the configured `bridge` directory. The
native app is its only writer. The plugin reads it and bridge state, selects one
exact `Claude Code` + session ID + project binding, checks global/group switches,
and builds only that group's note block. The editor's selected group is not an
identity signal. Note text is not written into adapter status records.

For Claude, use `/sticky-status` for the delivery result. The native footer shows
whether Automatic is on; the Details snapshot and byte preview currently use
the Codex format. They are not a Claude delivery log or its exact byte count.

Automatic context is capped at **2,000 UTF-8 bytes including the wrapper**.
Malformed, oversized, or ambiguous enabled data stops that submission with an
explanation; it is not silently truncated. Empty or paused notes add no context.
Normal submissions from the composer, Desktop/SDK host, or user remote bridge
are eligible; slash commands, meta prompts, other plugins, scheduled triggers,
and peer/background messages are skipped. This is a per-user-submission path,
not a promise to reinsert at every internal model step or after compaction.

The prototype snapshots notes during submission. Editing or pausing while a
request is already being handed to the host cannot retract that request. Wait for
Save before sending. A host timeout or a different hook can still prevent delivery;
check status and the response. Runtime validation is not proof of compatibility
with all Desktop, terminal, VS Code, or organization-managed clients.

## Local checks

```sh
node --test development/integrations/claude-code/tests/*.test.js
claude plugin validate development/integrations/claude-code
claude plugin test development/integrations/claude-code
```

The last command uses the real Mods dispatcher with in-memory world fixtures. It
needs no model call, credentials, or network. These checks do not install a plugin
or change a user's notebook. Run the actual short demo separately before recording.
