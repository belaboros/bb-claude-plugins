---
name: allow-locally-uv
description: Let sandboxed Bash commands use uv in this project only, by adding the smallest necessary exceptions (uv's cache and Python folders, and PyPI) to .claude/settings.local.json. Use when uv or uvx fails in the Claude Code sandbox, for example with "Operation not permitted" on ~/.cache/uv or ~/.local/share/uv.
argument-hint: "[offline]"
disable-model-invocation: true
allowed-tools: Bash(python3 -I "${CLAUDE_SKILL_DIR}/scripts/uv_settings.py"), Bash(python3 -I "${CLAUDE_SKILL_DIR}/scripts/uv_settings.py" --offline), Bash(git check-ignore *), Bash(uv run --offline --no-project python -V)
---

# Allow uv in this project

Add what uv needs to `.claude/settings.local.json` in the project root, with a command that the user runs. It changes only that file: not the user settings, not the shared `.claude/settings.json`, no commit.

Option from the user (may be empty): $ARGUMENTS

| Exception | Why uv needs it | Cost |
|---|---|---|
| read and write uv's cache (`~/.cache/uv`) | it unpacks packages and builds environments there | commands can change cached packages that other projects use, also outside the sandbox |
| read uv's Python folder (`~/.local/share/uv/python`) | it looks there for Python versions, even if it then uses another one | none worth mentioning |
| `pypi.org`, `files.pythonhosted.org` | it downloads packages that aren't cached yet | commands can download and run any package from PyPI |

With `offline`, the PyPI hosts are left out, and only cached packages work.

Never add more than this, such as `uv *` in `sandbox.excludedCommands` (it would run any Python code outside the sandbox), an allow rule for `uv run`, or a parent folder such as `~/.cache`.

## Steps

1. **Work out the change.** Add `--offline` if the user gave `offline`. Any other option → say that only `offline` exists, and stop.

   ```bash
   python3 -I "${CLAUDE_SKILL_DIR}/scripts/uv_settings.py"
   ```

   It asks uv for its real folders and prints the entries to add and the command that saves them. It changes nothing itself. An error → report it and stop. Nothing to add → go to step 3.

2. **Hand over the command.** Claude Code doesn't let Claude write its own settings files, so the user saves the change. Don't try the Write or Edit tool, and don't run the command yourself. Put in the chat:

   - the entries it will add, and their cost from the table
   - the printed command, unchanged, in its own `bash` code block, to run in a normal terminal. It keeps everything that is already in the file, and creates the file if it is missing.
   - if `git check-ignore .claude/settings.local.json` matches nothing: that the file could get committed, and a suggestion to ignore it

   Then stop, and ask the user to say when it's done. Continue with step 3 after that.

3. **Test** the folders:

   ```bash
   uv run --offline --no-project python -V
   ```

   - It prints a Python version → the folders work. PyPI wasn't tested.
   - "Operation not permitted" → the command wasn't run, or the new settings aren't active yet. If the user ran it, ask the user to start a new session and run this command again.

4. **Report** in a few lines: the entries added (or that nothing changed), the test result, and the cost from the table for what was added. To undo it, remove the entries from the file. Two things still need more than this:
   - Installing a new Python version (`uv python install`) writes to uv's Python folder and downloads from GitHub. Do that in a normal terminal.
   - Taking screenshots with Playwright also needs a browser. `/bb-security:review` tests that.
