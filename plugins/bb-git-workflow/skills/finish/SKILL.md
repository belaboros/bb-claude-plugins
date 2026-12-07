---
name: finish
description: Finish the current work the way this project does it. Commits all changes, then brings them to the main branch with the branching strategy saved in .bb-git-workflow.json (direct, local-merge, pr-auto-merge or pr-human-merge) and cleans up the branch.
argument-hint: "[commit message]"
disable-model-invocation: true
allowed-tools: Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git add:*), Bash(git restore:*), Bash(git commit:*), Bash(git push:*), Bash(git switch:*), Bash(git pull:*), Bash(git fetch:*), Bash(git branch:*), Bash(git merge:*), Bash(git merge-base:*), Bash(git rev-parse:*), Bash(git rev-list:*), Bash(git symbolic-ref:*), Bash(git ls-remote:*), Bash(git remote:*), Bash(gh auth status:*), Bash(gh repo view:*), Bash(gh pr view:*), Bash(gh pr create:*), Bash(gh pr checks:*), Bash(${CLAUDE_SKILL_DIR}/scripts/wait-for-checks.sh:*), Bash(${CLAUDE_SKILL_DIR}/scripts/direct-push-allowed.sh:*), Bash(gh pr update-branch:*), Bash(gh pr merge:*)
---

# Finish the current work

Commit everything and bring it to the main branch, following the project's branching strategy.

Commit message from the user (may be empty): $ARGUMENTS

## Rules

- Running this command is the user's approval for every step of the saved strategy, including merging, pushing and deleting the finished short-lived branch locally and on the remote. Don't ask again unless a step says so or fails.
- Stop at the first failing step and report it with its output and the state things are in.
- Follow only the saved strategy. Never fall back to another one, for example merging locally because a pull request isn't possible.
- Never use `--no-verify`, `--force`, `--amend`, `--admin` or `git reset --hard`. Never delete the main branch or the `workBranch`.

## 1. Orient (change nothing yet)

Work from the repo root (`git rev-parse --show-toplevel`).

- Read `.bb-git-workflow.json`. Missing, or `strategy` isn't one of the four → stop and tell the user to run `/bb-git-workflow:select-branching-strategy`. Don't guess a strategy.
- `<main>` is `mainBranch` from that file. If that is missing: `git symbolic-ref --short refs/remotes/origin/HEAD` with `origin/` stripped, otherwise `main`, otherwise `master`.
- Detached HEAD, or a merge, rebase or cherry-pick in progress → stop.
- `git remote`: examples below use `origin`; use the only remote if it has another name, ask if there are several and none is `origin`. With a remote, run `git fetch --prune`.
- Look at `git status`, the current branch, and the commits that aren't on main yet.

Then check that the strategy can work here:

- `pr-*`: `gh auth status` and `gh repo view` must succeed. If not → stop; a pull request isn't possible.
- `direct` and `local-merge` with a GitHub remote: if `gh repo view` works, run `${CLAUDE_SKILL_DIR}/scripts/direct-push-allowed.sh <main>`. It says `no` → stop: the push would be rejected, so the strategy and the GitHub settings don't fit together. Suggest `/bb-git-workflow:select-branching-strategy` or changing the protection. `unknown` → continue.

## 2. Get on the right branch (before committing)

| Strategy | On main | On another branch |
|---|---|---|
| `direct` | stay | stop and ask: this project works on main directly |
| `local-merge` without `workBranch`, `pr-*` | uncommitted changes, or (`pr-*` only) unpushed commits → create a branch | stay |
| `local-merge` with `workBranch` | uncommitted changes → switch to `workBranch` | on `workBranch`: stay. On any other: stop and ask whether it goes into `workBranch` or main |

- **Create a branch:** `git switch -c <name>`. The changes come along. Follow the project's branch naming (CLAUDE.md, names in `git log --merges`), otherwise `<type>/<short-topic>` such as `feat/union-ranges`.
- **Switch to `workBranch`:** `git switch <workBranch>`, or `git switch -c <workBranch>` if it doesn't exist. If it has commits that main lacks → stop and ask first, because finishing would merge those too. If git refuses because of the changes → stop.

## 3. Commit (skip if there are no changes)

- `git add -A`, then read `git diff --cached`.
- Never commit secrets or local-only files (`.env*` except examples such as `.env.example`, credentials, keys, `*.local.*`, `.claude/settings.local.json`), or anything the project's CLAUDE.md or docs say must not be committed. Unstage them with `git restore --staged <path>` and report them.
- Message given → use it as the subject as written (add a body only if the user's text has one).
- No message → write one in the style of the recent commits: a short imperative subject (≤ 72 chars, Conventional Commits style such as `feat:`, `fix:`, `docs:` when it fits), a blank line, and a body only when the why isn't obvious.
- Add the attribution trailer the session asks for, if any.
- If a pre-commit hook fails, fix the cause, re-stage, and commit again. If a hook only reformatted files, re-stage and commit again.

Then follow the section of the saved strategy.

## 4a. `direct`

- No remote → done.
- `git push -u origin <main>`. Rejected because the remote moved → `git pull --rebase=merges`, then push again. On a conflict: stop and list the files.

## 4b. `local-merge`

The work branch is `workBranch`, or the current short-lived branch.

1. Nothing on the work branch that main lacks → skip to step 4 if main has unpushed commits; otherwise say there is nothing to finish and stop.
2. `git switch <main>`. With a remote: `git merge --ff-only origin/<main>` (nothing to do if main is only ahead). Main and `origin/<main>` have diverged → switch back to the work branch and stop.
3. `git merge --no-ff --no-edit <work branch>`. On a conflict: note the files, `git merge --abort`, switch back to the work branch, and stop. Suggest merging main into the work branch to resolve it there.
4. With a remote: `git push origin <main>`. Rejected because the remote moved → `git pull --no-rebase --no-edit` (a rebase would flatten the merge commit), then push again. On a conflict there: `git merge --abort` and stop. Any other rejection → stop; the merge exists only locally.
5. Clean up:
   - **`workBranch`:** keep it. `git switch <workBranch>`, `git merge --ff-only <main>`, and push it if it exists on the remote.
   - **Short-lived branch:** `git branch -d <branch>`. If it exists on the remote: `git push origin --delete <branch>`. Stay on main.

## 4c. `pr-auto-merge` and `pr-human-merge`

1. **Find the pull request** of the current branch: `gh pr view --json number,url,state,isDraft,baseRefName,headRefOid,reviewDecision`.
   - On main with nothing to finish → say so and stop.
   - Merged, and its `headRefOid` is the current HEAD → the work is already on main. Go to step 6.
   - Open, but its base isn't `<main>` → stop.
   - Closed without merging, and its `headRefOid` is the current HEAD → stop and ask. Somebody decided against it.
   - Any other merged or closed one belongs to older work: ignore it.
2. **Push.** No commits that `origin/<main>` lacks → nothing to finish, stop. Otherwise `git push -u origin <branch>`. Rejected because the remote branch moved → `git pull --no-rebase --no-edit`, then push again. On a conflict: stop and list the files.
3. **Open the pull request** if there is no open one: `gh pr create --base <main> --head <branch> --title "<subject>" --body "<summary of all commits on the branch>"`. End the body with the attribution line the session asks for, if any.

**`pr-human-merge` stops here.** Never merge, approve or enable auto-merge on the pull request, even if its checks are green and it is approved. Report its link, the current state of its checks and review, and that a person reviews and merges it on GitHub. Running `/bb-git-workflow:finish` again on this branch after the merge cleans up.

**`pr-auto-merge` continues:**

4. **Wait for the checks** of exactly the commit you pushed.
   - Draft, or `reviewDecision` is `CHANGES_REQUESTED` → stop.
   - Run `${CLAUDE_SKILL_DIR}/scripts/wait-for-checks.sh <HEAD sha>` in the foreground with a timeout of 600000 ms, as a command of its own. Not in the background: the permissions of this skill end with the turn.
   - Exit 0: all passed. Exit 8: not done yet, run it again. Exit 2: stop and report the error.
   - Exit 3: no checks appeared within 2 minutes. Continue only if the repo has no CI for pull requests (no workflow in `.github/workflows/` that runs on `pull_request`, and no other CI config). Otherwise stop.
   - Exit 1: a check failed → stop, report it with its link, and leave the pull request and the branch in place.
5. **Merge:** `gh pr merge --merge --match-head-commit <HEAD sha>`.
   - The branch is behind main → `gh pr update-branch`, `git pull --ff-only`, and back to step 4.
   - Anything else blocks it (required approval, open conversations, merge commits not allowed) → stop and report what is missing.
   - `gh pr view --json state` must say `MERGED` before you go on.
6. **Clean up**, only for a pull request in state `MERGED` whose `headRefOid` is the branch's HEAD.
   - Uncommitted files left → they were left out on purpose in section 3; leave them in place.
   - `git switch <main>`, `git pull --ff-only`. If that fails → stop and report it.
   - Delete the branch on the remote if it is still there (`git ls-remote --heads origin <branch>`): `git push origin --delete <branch>`.
   - `git branch -d <branch>`. Git refuses after a squash or rebase merge, because the commits on main are different ones. The check above proves that the work was merged, so `git branch -D <branch>` is fine in this case, and only in this case.
   - `git fetch --prune`.

## 5. Report

In a few lines: the strategy, the commit(s), the pull request link if there is one, what reached main (or what it is waiting for), which branches were deleted or kept, the branch you are on now, and any files left out.
