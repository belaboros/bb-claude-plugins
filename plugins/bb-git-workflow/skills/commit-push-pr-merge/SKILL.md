---
name: commit-push-pr-merge
description: Commit all changes, push, and on a feature branch merge it into the main branch through a GitHub PR once its checks pass, then delete the branch locally and on the remote. For GitHub repos, including ones with a protected main branch.
argument-hint: "[commit message]"
disable-model-invocation: true
allowed-tools: Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git add:*), Bash(git restore:*), Bash(git commit:*), Bash(git push:*), Bash(git switch:*), Bash(git pull:*), Bash(git fetch:*), Bash(git branch:*), Bash(git merge:*), Bash(git rev-parse:*), Bash(git symbolic-ref:*), Bash(git remote:*), Bash(gh pr:*), Bash(gh auth status:*)
---

# Commit, push, merge through a PR

Finish a feature branch on GitHub: commit everything, push, open a PR to the main branch (or reuse the open one), wait for its checks, merge it with a merge commit, and delete the branch locally and on the remote.

Commit message from the user (may be empty): $ARGUMENTS

## Context

- Branch: !`git rev-parse --abbrev-ref HEAD`
- Changes: !`git status --short`
- Upstream and commits ahead (no `...origin/` part means the branch has no upstream yet): !`git status -sb --untracked-files=no`
- Recent commit messages: !`git log --oneline -5`

## Rules

- Running this command is the user's approval for every step, including the merge and deleting the branch locally and on the remote. Don't ask again unless a step fails.
- Stop at the first failing step and report it with its output.
- Never use `--no-verify`, `--force`, `--amend` or `git reset --hard`. Never delete the main branch.

## Steps

1. **Orient.** Main branch: `git symbolic-ref --short refs/remotes/origin/HEAD` with `origin/` stripped, otherwise `main`, otherwise `master`.
   - No remote (`git remote`) → stop and tell the user to use `/commit-merge` instead.
   - Detached HEAD, or a merge, rebase or cherry-pick in progress → stop and report it.
   - On main with no changes and no unpushed commits → say there is nothing to do and stop.

2. **Commit** (skip if there are no changes).
   - `git add -A`, then read `git diff --cached`.
   - Never commit secrets or local-only files (`.env*`, credentials, keys, `*.local.*`, `.claude/settings.local.json`). Unstage any such file with `git restore --staged <path>` and tell the user it was left out.
   - Also unstage anything the project's CLAUDE.md or docs say must not be committed (for example data folders marked as ignored), and say so.
   - Message given → use it as the subject as written (add a body only if the user's text has one).
   - No message → write one in the style of the recent commits: a short imperative subject (≤ 72 chars, Conventional Commits style such as `feat:`, `fix:`, `docs:` when it fits), a blank line, and a body only when the why isn't obvious.
   - Add the attribution trailer the session asks for, if any.
   - If a pre-commit hook fails, fix the cause, re-stage, and make a new commit. If a hook only reformatted files, re-stage and commit again.

3. **Push.** `git push -u origin <branch>`.
   - On main this is the end: report and stop.
   - GitHub rejects the push because main is protected → say so and suggest `git switch -c <branch>` and running the command again. Don't do it unasked.

4. **Open the PR** (feature branch only).
   - `gh` missing or not logged in (`gh auth status` fails) → go to step 7.
   - `gh pr view --json number,url,state`. An open PR → reuse it.
   - No open PR → `gh pr create --base <main> --head <branch> --title "<subject>" --body "<summary of all commits on the branch>"`. End the body with the PR attribution line the session asks for, if any.

5. **Wait for the checks.** `gh pr checks --watch --fail-fast`.
   - A check fails → stop, report it with `gh pr checks`, and leave the PR and the branch in place.
   - The PR has no checks (`gh` says none were reported) → continue.

6. **Merge and delete.** `gh pr merge --merge --delete-branch`.
   - GitHub says the branch is behind main → `gh pr update-branch`, then back to step 5.
   - Afterwards: `git switch <main>`, `git pull --ff-only`, `git fetch --prune`, and `git branch -d <branch>` if it still exists (`-d`, never `-D`).
   - Then go to step 8.

7. **Fallback without `gh`.**
   - `git switch <main>`, `git pull --ff-only`.
   - `git merge --no-ff <branch>`. On conflict: stop and list the conflicting files.
   - `git push origin <main>`. Rejected → stop: the main branch is protected and the merge must go through a PR (install or log in to `gh`).
   - `git branch -d <branch>`, `git push origin --delete <branch>`.

8. **Report** in a few lines: the commit(s), the PR link, the merge commit on main, that the branch was deleted locally and on the remote, and any files left out.
