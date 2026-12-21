---
name: review
description: Review what the current Claude Code session can access and help tighten the settings. Shows the accessible directories, the default approach per settings level (deny all + whitelist, or allow all + blacklist), warns about access to ~/.ssh and to anything outside the project and temp folder, and checks whether the bb-* skills can run. Use when the user asks whether their Claude settings, permissions or sandbox are safe, or what Claude can access.
argument-hint: "[what you want to protect or allow]"
allowed-tools: Bash(python3 -I "${CLAUDE_SKILL_DIR}/scripts/review_access.py" *), Bash(git fetch --dry-run), Bash(git push --dry-run *), Bash(gh auth status)
---

# Review what this session can access

Show what the session can reach, compare it with what the user wants, and help close the gap. The target is **deny all + the minimum necessary whitelist**, unless the user asks for something else.

The user's expectations (may be empty): $ARGUMENTS

## Rules

- Change nothing until the user has approved the exact change (step 5).
- Never open, list or copy anything in `~/.ssh` or another credential folder to prove that it is accessible. The script checks access without opening files.
- If something is blocked, that is a result, not an obstacle. Don't try another tool or path to get around it.
- Say what was tested, what follows from settings, and what is unknown. Never report unknown as safe.

## 1. Collect

```bash
python3 -I "${CLAUDE_SKILL_DIR}/scripts/review_access.py" --session-id "${CLAUDE_SESSION_ID}" --browser
```

- If your context describes the sandbox of this session (allowed and denied paths), add `--also <path>` for each allowed path outside the project, so that it gets tested too.
- **A settings file is "not readable":** the sandbox hides it from Bash. Ask the user to run this in their own terminal, from the project folder, and to paste the output. Give them the command with the real path filled in. Until then, the approach of that level is unknown; `/permissions`, `/sandbox` and `/status` also show parts of it.

  ```bash
  python3 -I "${CLAUDE_SKILL_DIR}/scripts/review_access.py" --settings-only
  ```

## 2. Add what the script can't see

- **Read and Edit tools.** They run outside the Bash sandbox and follow the permission rules and mode, so a folder that is closed to Bash can still be open to them. `~/.ssh` is closed to them only with `permissions.blockReadsOutsideWorkingDirectories` or a `Read(~/.ssh/**)` deny rule. In auto mode, reads outside the project need no prompt by default.
- **Working directories and mode of this session**, from your context: directories added with `--add-dir` or `/add-dir`, and the permission mode.
- **MCP servers, hooks and excluded commands** also run outside the sandbox. Name the ones you know of.

## 3. Test GitHub access

Only if the project has a remote. Run each as a Bash call of its own, with nothing around it, because exceptions in `sandbox.excludedCommands` usually match only the plain command:

1. `git fetch --dry-run`
2. `git push --dry-run --no-verify origin HEAD` (use the project's remote; this sends no commits, and skips the hooks)
3. `gh auth status`: needed only if `strategy` in `.bb-git-workflow.json` is `pr-auto-merge` or `pr-human-merge`; otherwise a failure is only a note

`/commit` needs none of them, `/commit-push` needs 2, `/finish` needs 1 and 2, plus 3 for the `pr-*` strategies. A rejected push (such as non-fast-forward) still proves that access works. A sandbox or sign-in error means that the skill can't push from this session; it doesn't mean that the user is logged out. If the sandbox refused only the host, report which one; the Bash call may be able to request it (`allowed_domains` in auto mode), but SSH keys stay hidden from sandboxed commands.

## 4. Report

Start with a verdict of one or two sentences. Then:

1. **Warnings**, worst first. Always state the result for `~/.ssh`, separately for Bash and for the Read tool. Then everything accessible outside the project and the temp folder. For each: what it exposes, and whether something needs it.
2. **Default approach**: the script's table per level, plus the merged result. Lists of all levels are combined, and a deny rule of any level beats every allow rule.
3. **Accessible directories**: path, read or write, and why it is accessible, if known. Mention system folders in one line: programs need to read them.
4. **bb-\* skills**: one row per skill with works, fails or not verified, and the smallest fix. Combine the script's checks with step 3. A passed check means that the known requirements are met; the skill itself wasn't run.

## 5. Help tighten it

If the settings already match the user's expectations, say so and stop. Otherwise show the change as JSON for each file, and explain each key in a few words. Start from this for `~/.claude/settings.json`, and leave out what is already there:

```json
{
  "permissions": {
    "blockReadsOutsideWorkingDirectories": true,
    "blockWritesOutsideWorkingDirectories": true,
    "deny": ["Read(~/.ssh/**)", "Edit(~/.ssh/**)"]
  },
  "sandbox": {
    "enabled": true,
    "failIfUnavailable": true,
    "allowUnsandboxedCommands": false
  }
}
```

The whitelist gets only what a failing check needs:

| Needed for | Smallest exception | Cost |
|---|---|---|
| `save-chat-history` | `sandbox.filesystem.allowRead`: this project's folder under `~/.claude/projects/`, in `.claude/settings.local.json` | Bash can read this project's old sessions |
| `git push`, `git fetch` | `sandbox.excludedCommands`: `git push *`, `git fetch *` | they run outside the sandbox, with your SSH keys, and so do the repository's hooks |
| `gh` (`pr-*` strategies) | `sandbox.excludedCommands`: `gh *` | `gh` runs outside the sandbox and can do everything its token allows |
| `bb-visual-style` (uv) | `/bb-security:allow-locally-uv`: opens uv's cache and Python folders and PyPI, in `.claude/settings.local.json` | commands can change cached packages that other projects use |

Watch out for:

- **Paths:** in `sandbox.filesystem.*`, `/x` is absolute, and `./x` means the project in project settings but `~/.claude` in user settings. In `Read(...)` and `Edit(...)` rules, `/x` is **not** absolute; use `//x` or `~/x`.
- **A deny rule can't have exceptions:** `Read(~/**)` as a deny rule would also block the project. Use the `block…OutsideWorkingDirectories` keys for deny all.
- **Excluded commands that run project code** (`npm run …`, `make …`, test runners): Claude can edit what they execute, so they undo the sandbox. Best is to run them inside it. If that's impossible, keep the exception in the one project that needs it (`.claude/settings.local.json`), without an allow rule.
- **Existing exceptions** that nothing needs should go, not only new ones be added.
- **Versions:** these keys need a recent Claude Code (2.1.341 or later for everything named here). Check `claude --version` if a key seems to have no effect.

Ask which changes to make with AskUserQuestion, naming each file. Then edit only the approved files with the Edit tool, keep all other keys, and check that the JSON is still valid. If the edit is blocked, give the user the finished JSON to paste.

Finally, tell the user to start a new session and run `/bb-security:review` again: only that proves that the new settings do what they should and that the skills still run.
