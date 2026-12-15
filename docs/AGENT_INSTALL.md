# Ask an agent to install Sticky Notes

Open the project where you plan to use Sticky Notes. Paste the prompt for your client into a local coding agent on your Mac. The [installation skill](../skills/install-sticky-notes/SKILL.md) includes the commands and checks.

## Codex

```text
Set up Sticky Notes for Codex in this project on my Mac. Use the existing checkout or clone https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents into a permanent folder. Follow skills/install-sticky-notes/SKILL.md. Show me the project path and the proposed hooks before installing them. Ask before using my Codex quota for the four test prompts. Once installed, connect this chat and show me which group to select.
```

## Claude Code

```text
Set up Sticky Notes for Claude Code on my Mac. Use the existing checkout or clone https://github.com/ZhuoningXu/Sticky-Notes-for-Code-Agents into a permanent folder. Follow skills/install-sticky-notes/SKILL.md. Build the app and the plugin ZIP, then show me how to upload it in Claude Desktop. Print the connection command with the full bridge path and explain how to enable automatic delivery.
```

For manual setup, follow the [Codex](SETUP.md) or [Claude Code](GETTING_STARTED.md) guide.

## Share the skill

```sh
python3 scripts/package_install_skill.py
```

The ZIP contains the setup instructions and the skill metadata. To reuse them, install the folder through your agent's skill manager. The app and Claude plugin are built separately on the target Mac.
