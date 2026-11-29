---
name: commit
description: Commit all current modifications (staged, unstaged and untracked) to the current branch, without merging or pushing.
argument-hint: "[commit message]"
disable-model-invocation: true
---

# Commit

Commit every modification in the working tree to the current branch. No merge, no push.

Commit message from the user (may be empty): $ARGUMENTS

## Steps

1. **Orient.** Run `git status` and `git branch --show-current`.
   - Working tree clean → say there is nothing to commit and stop.
   - Detached HEAD, or a merge, rebase or cherry-pick in progress → stop and report it.

2. **Stage everything.** Read `git diff`, `git diff --staged` and the list of untracked files, then stage all of them (modified, deleted and new files) with `git add -A`.
   - Exception: never commit secrets or local-only files (`.env*`, credentials, keys, `*.local.*`, `.claude/settings.local.json`). Unstage any such file with `git restore --staged <path>` and tell the user it was left out.

3. **Commit.**
   - Message given → use it as the subject as written (add a body only if the user's text has one).
   - No message → write one from the diff: a short imperative subject (≤ 72 chars, Conventional Commits style such as `feat:`, `fix:`, `docs:` when it fits), a blank line, and a body only when the why isn't obvious.
   - Add the attribution trailer the session asks for, if any.
   - If a pre-commit hook fails, fix the cause, re-stage, and make a new commit. Never use `--no-verify` or `--amend`.

4. **Report** in 1-2 lines: branch, commit hash and subject, and any files left out.
