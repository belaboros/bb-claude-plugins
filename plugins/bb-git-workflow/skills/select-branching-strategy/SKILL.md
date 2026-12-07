---
name: select-branching-strategy
description: Choose how finished work reaches the main branch in this project (direct, local-merge, pr-auto-merge or pr-human-merge) and save the choice in .bb-git-workflow.json. Use to set, show or change a project's branching strategy.
argument-hint: "[direct | local-merge [work-branch] | pr-auto-merge | pr-human-merge [approvals]]"
disable-model-invocation: true
allowed-tools: Read(/${CLAUDE_PLUGIN_ROOT}/references/**)
---

# Select the branching strategy

Save one of the four supported branching strategies for this project. Changes only `.bb-git-workflow.json`: no commit, no push, no new branches, no change to GitHub settings.

Choice from the user (may be empty): $ARGUMENTS

Read `${CLAUDE_PLUGIN_ROOT}/references/branching-strategies.md` first. It defines the strategies, the config keys and the GitHub protection that fits each one.

## Steps

1. **Look at the project.** Work from the repo root (`git rev-parse --show-toplevel`); not a git repo → stop and say so.
   - Current choice: `.bb-git-workflow.json`, if it exists.
   - Main branch: `mainBranch` from that file, otherwise `git symbolic-ref --short refs/remotes/origin/HEAD` with `origin/` stripped, otherwise `main`, otherwise `master`.
   - Remote: `git remote -v`. Permanent branches such as `dev` or `develop`: `git branch -a`.
   - GitHub remote and `gh` logged in → read the protection of main, without changing it. Check both kinds:
     - `gh api repos/{owner}/{repo}/branches/<main>/protection` (404 "Branch not protected" = none; any other error = unknown)
     - `gh api repos/{owner}/{repo}/rules/branches/<main>` (an empty list = none)
   - What the project's CLAUDE.md says about branches and merging.

2. **Choose.**
   - Strategy given → use it. An unknown name → list the four and stop.
   - Nothing given → ask with AskUserQuestion, offering the four strategies. Put the one that fits what you found first, marked as recommended, with the reason. Mention the current choice if there is one.
   - `local-merge` without a work branch given → ask whether work happens on short-lived branches or on one permanent branch (suggest an existing `dev` or `develop`).
   - `pr-human-merge` without a number given → ask whether there is a single maintainer (`0`) or a team (`1`).
   - A `pr-*` strategy without a GitHub remote → save it if the user wants it, and say it can't work until there is one.

3. **Save** `.bb-git-workflow.json` with only the keys the strategy uses. Leave it untouched if it already says the same.
   - `git check-ignore .bb-git-workflow.json` matches → tell the user the file is ignored, so other clones won't get the choice.

4. **Compare** the choice with what you found, and list each mismatch with its fix. Don't fix any of them unasked:
   - GitHub protection that differs from the table in the reference. Say "unknown" if it couldn't be read. If the project has a script that applies the protection, name it.
   - CLAUDE.md or docs that describe another strategy.
   - A `workBranch` that doesn't exist yet → `git switch -c <workBranch> <main>`.

5. **Report** in a few lines: the strategy and what `/bb-git-workflow:finish` will do with it, whether the file changed, the mismatches, and that the file still has to be committed if it changed.
