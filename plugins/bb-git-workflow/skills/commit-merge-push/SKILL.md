---
name: commit-merge-push
description: Commit the current changes, merge the working branch into the main branch, and push to the remote. For local repos that have a remote.
argument-hint: "[optional hint for the commit message]"
disable-model-invocation: true
---

# Commit, merge, push

Finish the current piece of work in a repo that has a remote: commit, merge into the main branch, push.
For GitHub repos with a protected main branch, or when the merge should go through a PR, use `/commit-push-pr-merge` instead.

User hint for the commit message (may be empty): $ARGUMENTS

## Steps

1. **Orient.** Run `git status`, `git branch --show-current`, `git remote -v`.
   - Main branch: use `git symbolic-ref --short refs/remotes/origin/HEAD` (strip `origin/`), otherwise `main`, otherwise `master`.
   - No remote → stop and tell the user to use `/commit-merge` instead.
   - A merge, rebase or cherry-pick in progress → stop and report it.

2. **Commit** (skip if the working tree is clean).
   - Read `git diff` and `git diff --staged`. Stage the related changes with explicit paths, not `git add -A` blindly.
   - Never stage secrets or local-only files (`.env*`, credentials, keys, `*.local.*`, `.claude/settings.local.json`). If one is modified, leave it out and say so.
   - Message: a short imperative subject (≤ 72 chars, Conventional Commits style such as `feat:`, `fix:`, `docs:` when it fits), a blank line, and a body only when the why isn't obvious. Use the user's hint if given. Add the attribution trailer the session asks for, if any.
   - If a pre-commit hook fails, fix the cause and make a new commit. Never use `--no-verify`.

3. **Merge** (skip if already on the main branch).
   - `git switch <main>` then `git pull --ff-only`.
   - `git merge --no-ff <branch>`. On conflict: stop, list the conflicting files, and ask how to proceed. Do not resolve non-trivial conflicts on your own.

4. **Push.**
   - On main: `git pull --rebase` first if the remote moved, then `git push`.
   - Never force-push the main branch.

5. **Clean up.** Delete the merged feature branch locally (`git branch -d`). If it also exists on the remote, ask before deleting it there.

6. **Report** in 2-4 lines: commit hash and subject, what was merged where, push result.
