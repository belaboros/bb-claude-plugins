---
name: save-chat-history
description: Save the current Claude Code conversation, including each subagent's prompt and replies, as a readable Markdown file under docs/sessions in the project. Use when the user asks to save, export or archive the chat history or session.
argument-hint: "[name]"
---

# Save chat history

Export this session's transcript to `docs/sessions/` in the project root.

Name (optional, may be empty): $ARGUMENTS

Always save, without asking for confirmation, whatever `.bb-session-tools.json` says: running this skill is an explicit request. The default in that file (`true`, `false` or `ask`, set with `/bb-session-tools:set-default-for-saving-chat-history`) only decides what the project's `SessionEnd` hook does when a session ends.

## Steps

1. Run the exporter (Python 3, standard library only). Pass `--name` only when a name was given above; otherwise leave it out, and do not make one up.

   ```bash
   python3 -I "${CLAUDE_SKILL_DIR}/scripts/export_transcript.py" \
     --session-id "${CLAUDE_SESSION_ID}" \
     --project-dir "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" \
     --out-dir docs/sessions \
     --name "<name>"
   ```

   It finds the transcript under `~/.claude/projects/`, writes `docs/sessions/YYYYMMDD-HHMMSS[-name]-<id8>.md` and prints the path. The timestamp is the session start; `<id8>` is the first 8 characters of the session id. Saving the same session again replaces its earlier file, even if the name changed.

   The file holds the user's and Claude's messages only: tool calls and tool output are left out. Every subagent appears as a quoted block where it was launched, with the prompt(s) it got and its replies, again without its tool calls and output.

2. Add a `## Summary` section (3-6 bullets: goal, decisions, outcome, open items) right before the file's `## Transcript` heading.

3. Report the file path. Do not commit it unless asked.
