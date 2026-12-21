---
name: enable-locally-npm
description: Let sandboxed Bash commands use npm and npx in this project only, by adding the smallest necessary exceptions (npm's cache folder and the npm registry) to .claude/settings.local.json. Use when npm or npx fails in the Claude Code sandbox, for example with EPERM on ~/.npm or a blocked registry.npmjs.org.
disable-model-invocation: true
allowed-tools: Bash(python3 -I "${CLAUDE_SKILL_DIR}/scripts/npm_settings.py"), Bash(git check-ignore *), Bash(npm view npm version --prefer-online)
---

# Enable npm in this project

Add what npm needs to `.claude/settings.local.json` in the project root, with a command that the user runs. It changes only that file: not the user settings (`~/.claude/settings.json`), not the shared `.claude/settings.json`, no commit.

| Exception | Why npm needs it | Cost |
|---|---|---|
| read and write npm's cache (`~/.npm`) | it stores downloaded packages, logs and the tools started by `npx` there | commands can change cached packages and `npx` tools that other projects use, also outside the sandbox |
| `registry.npmjs.org` | it downloads packages and checks them for known vulnerabilities | commands can download and run any package from npm, and send data to the registry |

Never add more than this, such as `npm *` in `sandbox.excludedCommands` (it would run any project script outside the sandbox), an allow rule for `npm run` or `npx`, or access to `~/.npmrc` (it can hold a publish token).

## Steps

1. **Work out the change.**

   ```bash
   python3 -I "${CLAUDE_SKILL_DIR}/scripts/npm_settings.py"
   ```

   It asks npm for its real cache folder and prints the entries to add and the command that saves them. It changes nothing itself. An error → report it and stop. Nothing to add → go to step 3.

2. **Hand over the command.** Claude Code doesn't let Claude write its own settings files, so the user saves the change. Don't try the Write or Edit tool, and don't run the command yourself. Put in the chat:

   - the entries it will add, and their cost from the table
   - the printed command, unchanged, in its own `bash` code block, to run in a normal terminal. It keeps everything that is already in the file, and creates the file if it is missing.
   - if `git check-ignore .claude/settings.local.json` matches nothing: that the file could get committed, and a suggestion to ignore it

   Then stop, and ask the user to say when it's done. Continue with step 3 after that.

3. **Test** the cache folder and the registry:

   ```bash
   npm view npm version --prefer-online
   ```

   - It prints a version → both work.
   - `EPERM`, or a blocked host → the command wasn't run, or the new settings aren't active yet. If the user ran it, ask the user to start a new session and run this command again. With `EPERM`, npm suggests `sudo chown` on the cache folder: the sandbox is the cause, so don't run or recommend that.

4. **Report** in a few lines: the entries added (or that nothing changed), any note the script printed, the test result, and the cost from the table for what was added. To undo it, remove the entries from the file. Some things still need more than this:
   - `npm publish`, `npm login` and `npm install -g`: do them in a normal terminal.
   - Packages that download from another host while installing (browsers, prebuilt binaries), and scripts that start a browser. `/bb-security:review` helps to find the smallest exception.
