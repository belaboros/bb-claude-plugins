---
name: commit-push
description: Commit all current modifications (staged, unstaged and untracked) to the current branch and push that branch to its remote branch.
argument-hint: "[commit message]"
disable-model-invocation: true
---

# Commit and push

Commit every modification in the working tree to the current branch, then push the branch to its remote branch. No merge.

Commit message from the user (may be empty): $ARGUMENTS

## Steps

1. **Orient.** Run `git status`, `git branch --show-current`, `git remote -v`.
   - No remote → stop and tell the user to use `/commit` instead.
   - Detached HEAD, or a merge, rebase or cherry-pick in progress → stop and report it.
   - Working tree clean → skip to step 4 (there may still be unpushed commits).

2. **Stage everything.** Read `git diff`, `git diff --staged` and the list of untracked files, then stage all of them (modified, deleted and new files) with `git add -A`.
   - Exception: never commit secrets or local-only files (`.env*`, credentials, keys, `*.local.*`, `.claude/settings.local.json`). Unstage any such file with `git restore --staged <path>` and tell the user it was left out.

3. **Commit.**
   - Message given → use it as the subject as written (add a body only if the user's text has one).
   - No message → write one from the diff: a short imperative subject (≤ 72 chars, Conventional Commits style such as `feat:`, `fix:`, `docs:` when it fits), a blank line, and a body only when the why isn't obvious.
   - Add the attribution trailer the session asks for, if any.
   - If a pre-commit hook fails, fix the cause, re-stage, and make a new commit. Never use `--no-verify` or `--amend`.

4. **Push.**
   - Branch has an upstream (`git rev-parse --abbrev-ref @{u}` succeeds) → `git push`.
   - No upstream → `git push -u origin <branch>` (use the only remote if it isn't called `origin`; ask if there are several).
   - Push rejected because the remote moved → `git pull --rebase`, then push again. On a rebase conflict: stop, list the conflicting files, and ask how to proceed.
   - Never force-push.
   - Nothing committed and nothing to push → say so.

5. **Report** in 2-3 lines: branch, commit hash and subject, push result (remote branch), and any files left out.
