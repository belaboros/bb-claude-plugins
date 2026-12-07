# Branching strategies

How finished work reaches the main branch. A project picks one; the choice is committed in `.bb-git-workflow.json`, so every clone and every session uses the same one. `/bb-git-workflow:select-branching-strategy` writes it, `/bb-git-workflow:finish` follows it.

| Strategy | Work happens on | How it reaches main | Who merges | Work branch afterwards |
|---|---|---|---|---|
| `direct` | main | commit (and push) | nobody, there is no merge | - |
| `local-merge` | a short-lived branch, or one permanent branch such as `dev` | `git merge --no-ff` locally, then push main | Claude, in `/finish` | short-lived: deleted; permanent: kept and fast-forwarded to main |
| `pr-auto-merge` | a short-lived branch | pull request, CI must pass | Claude, in `/finish`, once the checks are green | deleted, locally and on the remote |
| `pr-human-merge` | a short-lived branch | pull request, CI must pass, a person reviews | a person, on GitHub; Claude never merges | deleted, locally and on the remote, after the merge |

## When to pick which

- `direct`: one developer, small or experimental project. CI only reports after the push, so local hooks are the only gate.
- `local-merge`: one developer who wants main to stay releasable without using pull requests. Also works without a remote. CI can't block the merge here either.
- `pr-auto-merge`: CI is the gate and no reviewer is needed.
- `pr-human-merge`: more than one person, or changes that someone must look at before they land.

## Config file

`.bb-git-workflow.json` in the repo root (not in `.claude/`, where every write needs a permission prompt):

```json
{
  "strategy": "local-merge",
  "mainBranch": "main",
  "workBranch": "dev"
}
```

| Key | Used by | Meaning |
|---|---|---|
| `strategy` | all | one of the four names above |
| `mainBranch` | all | the branch finished work ends up on |
| `workBranch` | `local-merge` only, optional | name of the permanent work branch; leave it out for short-lived branches |
| `requiredApprovals` | `pr-human-merge` only | approvals GitHub should require. `0` for a single maintainer, because GitHub doesn't let authors approve their own pull request; `1` or more for a team |

Leave out keys that the strategy doesn't use.

## Matching GitHub protection of the main branch

The config file says what Claude does. GitHub enforces only what its own settings say, so the two must agree.

| Strategy | Require a pull request | Required status checks | Required approvals |
|---|---|---|---|
| `direct`, `local-merge` | off | off (they would reject the push: a new commit has no results yet) | - |
| `pr-auto-merge` | on | on | 0 |
| `pr-human-merge` | on | on | `requiredApprovals` |

Blocking force pushes and deletion of main suits all four.

With `requiredApprovals: 0`, GitHub can't tell a person's merge from one made with that person's credentials. "A person merges" is then a rule Claude follows, not one GitHub enforces.
