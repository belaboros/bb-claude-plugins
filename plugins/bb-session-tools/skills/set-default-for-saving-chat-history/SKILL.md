---
name: set-default-for-saving-chat-history
description: Choose whether this project saves a Claude Code session automatically when it ends (true, false or ask) and store the choice in .bb-session-tools.json. Use to set, show or change a project's default for saving the chat history.
argument-hint: "[true | false | ask]"
disable-model-invocation: true
---

# Set the default for saving the chat history

Save what happens to a session of this project when it ends. Changes only `.bb-session-tools.json` in the project root: no commit, no change to hooks or settings.

Choice from the user (may be empty): $ARGUMENTS

| Value | When a session ends |
|---|---|
| `true` | it is saved to `docs/sessions/` without asking |
| `false` | it is not saved, and nothing is asked |
| `ask` | a dialog asks whether to save it; no answer means it isn't saved |

Without the file, the default is `ask`. The default is only about the end of a session: `/bb-session-tools:save-chat-history` is an explicit request and always saves.

## Steps

1. **Look at the project.** Work from the project root (`git rev-parse --show-toplevel`, or the current folder outside git). Read `.bb-session-tools.json`, if it exists.

2. **Choose.**
   - `true`, `false` or `ask` given → use it. Anything else → list the three values and stop.
   - Nothing given → show the current default and ask with AskUserQuestion, offering the three values.

3. **Save** the choice as a string under `saveChatHistory`. Keep any other keys, and leave the file untouched if it already says the same.

   ```json
   {
     "saveChatHistory": "false"
   }
   ```

   If `git check-ignore .bb-session-tools.json` matches, tell the user that other clones won't get the choice.

4. **Check that something applies it.** This plugin has no hook of its own; the project's `SessionEnd` hook reads the file. Look in `.claude/settings.json`:
   - it runs `tools/sessions/save-session.sh --session-end` → the default works.
   - it runs `tools/sessions/save-session.sh --ask` → the project has an older version of the template, which always asks. Say that the default has no effect until `copier update --trust` brings the new hook.
   - no such hook → say that sessions are never saved automatically here, whatever the default is.

   Don't fix any of this unasked.

5. **Report** in a few lines: the default and what it does at the end of a session, whether the file changed, and that it still has to be committed if it did.
