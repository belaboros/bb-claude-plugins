---
name: commit-merge
description: Commit the current changes and merge the working branch into the main branch. For local-only repos without a remote.
argument-hint: "[optional hint for the commit message]"
disable-model-invocation: true
---

# Commit, merge (no remote)

Finish the current piece of work in a local-only repo: commit, then merge into the main branch.

User hint for the commit message (may be empty): $ARGUMENTS

## Steps

1. **Orient.** Run `git status`, `git branch --show-current`, `git remote -v`.
   - Main branch: `main` if it exists, otherwise `master`.
   - A remote exists → mention that `/commit-merge-push` would also push, then continue without pushing.
   - A merge, rebase or cherry-pick in progress → stop and report it.

2. **Commit** (skip if the working tree is clean).
   - Read `git diff` and `git diff --staged`. Stage the related changes with explicit paths, not `git add -A` blindly.
   - Never stage secrets or local-only files (`.env*`, credentials, keys, `*.local.*`, `.claude/settings.local.json`). If one is modified, leave it out and say so.
   - Message: a short imperative subject (≤ 72 chars, Conventional Commits style such as `feat:`, `fix:`, `docs:` when it fits), a blank line, and a body only when the why isn't obvious. Use the user's hint if given. Add the attribution trailer the session asks for, if any.
   - If a pre-commit hook fails, fix the cause and make a new commit. Never use `--no-verify`.

3. **Merge** (skip if already on the main branch).
   - `git switch <main>` then `git merge --no-ff <branch>`.
   - On conflict: stop, list the conflicting files, and ask how to proceed. Do not resolve non-trivial conflicts on your own.

4. **Clean up.** Delete the merged branch with `git branch -d <branch>`.

5. **Report** in 2-3 lines: commit hash and subject, what was merged where.
