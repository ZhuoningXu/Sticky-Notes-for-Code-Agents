# Install Sticky Notes and connect Claude Code

For Codex, follow steps 1 and 2, then switch to [Codex setup](SETUP.md). The rest of this guide uses the Code tab in Claude Desktop on macOS.

## 1. Check the requirements and clone

Use macOS 13+, Swift 5.9+, Git, and Python 3.9+ for plugin packaging. If Swift is missing, install the Apple Command Line Tools with `xcode-select --install`.

```sh
git clone https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents.git
cd Sticky-Notes-for-Code-Agents
```

Keep this folder in a permanent location. The plugin connects to a directory inside it, even when you're working on another project.

## 2. Build and open the native app

```sh
bash development/macos/build.sh
open "development/.cache/native-prototype/Sticky Notes.app" --args --data-directory "$PWD/development/.data/native-ui-prototype"
```

The unsigned development build opens a yellow note window. If it's hidden, use the menu bar icon → **Show note**. Try **Add** and **Copy**. Keep the app running while you connect a chat.

## 3. Package and install the Claude plugin

```sh
python3 scripts/package_claude_plugin.py
open -R "$PWD/development/.runs/sticky-notes-bridge.zip"
```

Sign in to Claude Desktop and choose **Plugins → Your plugins → Add → Upload plugin**. Upload the highlighted ZIP and look for **Sticky Notes Bridge → Added**. The ZIP contains the plugin code. Your notes stay on the Mac until you send them to a client.

<img src="images/demo/00-plugin-installed.png" alt="Sticky Notes Bridge in Claude Desktop's plugin list" width="740">

## 4. Choose a working folder

The [short article demo](../demo/README.md#short-article-demo) works in this checkout. For the [Python task](../demo/CLAUDE_RECORDING.md), run `python3 demo/prepare.py` and use the printed **Fresh coding workspace** path, including the final `repository` directory.

## 5. Open a new Claude Code session

Open **Code** in Claude Desktop and start a new local chat in the folder from step 4. In the folder picker, **Command + Shift + G** lets you enter the full path. If the commands haven't loaded, send `Reply READY only.` to start the chat. Live messages use your Claude account's quota.

## 6. Connect this session and select its note group

In Terminal, from the Sticky Notes checkout, print the command for your Mac.

```sh
printf '/sticky-connect %s\n' "$PWD/development/.data/native-ui-prototype/bridge"
```

Paste the printed line into the Claude Code chat. If you chose a custom data directory in step 2, use its `bridge` subfolder instead.

Run `/sticky-status` and pick the matching group in the note window. Compare the full ID with **… → Delivery & history → Next submission → Bound session**. Each chat has a different ID even though the bridge path stays the same.

<img src="images/demo/01-connected-note.png" alt="Connected note window with a chat selected" width="740">

## 7. Choose automatic delivery or manual Insert

Add a short instruction and wait for it to save. Turn on **Enable Sticky Notes**. If the bottom menu offers **Enable this conversation**, select it.

For [automatic delivery](CLAUDE_AUTOMATIC.md), run `/sticky-auto on` in the connected chat and send your task. For a draft you can review, run `/sticky-auto off`, type the task, and click **Insert** in Sticky Notes. The notes appear in Claude's draft. Press **Send** when you're ready.

## 8. Pause or disconnect

Use **Pause this conversation** to skip the notes for this chat. The top switch pauses all chats. To delete a connected group, run `/sticky-disconnect` in its chat first. Individual notes can be deleted at any time.

If `/sticky-connect` is missing, check that the plugin is marked **Added** and open a fresh local Code chat. If no group appears, check that the app is open and the bridge path belongs to its data directory.
