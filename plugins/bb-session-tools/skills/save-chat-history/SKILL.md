---
name: save-chat-history
description: Save the current Claude Code conversation as a readable Markdown file under doc/sessions in the project. Use when the user asks to save, export or archive the chat history or session.
argument-hint: "[optional short title]"
---

# Save chat history

Export this session's transcript to `doc/sessions/` in the project root.

Title hint (may be empty): $ARGUMENTS

## Steps

1. Pick a short kebab-case slug for the file: from the title hint if given, otherwise 3-6 words describing what the session was about.

2. Run the exporter (Python 3, standard library only):

   ```bash
   python3 -I "${CLAUDE_SKILL_DIR}/scripts/export_transcript.py" \
     --session-id "${CLAUDE_SESSION_ID}" \
     --project-dir "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" \
     --out-dir doc/sessions \
     --slug "<slug>"
   ```

   It finds the transcript under `~/.claude/projects/`, writes `doc/sessions/<YYYY-MM-DD-HHMM>-<slug>.md` and prints the path. Re-running for the same session overwrites the same file (matched by session id), so saving again later updates it.
   Add `--include-tools` if the user wants tool calls and results in the file (off by default, since they are long).

3. Prepend a `## Summary` section (3-6 bullets: goal, decisions, outcome, open items) right after the file's metadata block.

4. Report the file path. Do not commit it unless asked.
