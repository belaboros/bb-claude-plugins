# bb-claude-plugins

My personal Claude Code plugin marketplace: skills and commands for pet-project development and everyday office work.

## Plugins

| Plugin | Skills | Use in |
|---|---|---|
| `bb-git-workflow` | `/commit`, `/commit-push`, `/select-branching-strategy`, `/finish` (see [Branching strategies](#branching-strategies)) | every git project |
| `bb-security` | `/review`, `/allow-locally-uv [offline]`, `/enable-locally-npm` (see [Reviewing what a session can access](#reviewing-what-a-session-can-access)) | every project |
| `bb-session-tools` | `/save-chat-history [name]` (writes to `docs/sessions/`), `/set-default-for-saving-chat-history` (see [Saving the chat history](#saving-the-chat-history)) | every project |
| `bb-visual-style` | `/extract-color-scheme`, `/extract-design-guide`, `/extract-color-scheme-and-design-guide-from-webpage`, `/create-mock-ui`, `/create-architecture-diagram-for-user-journey` | projects that generate images, UI mocks, architecture diagrams or HTML pages |

## Install

Install or upgrade all plugins in `~/.claude` (user scope) to the latest version on GitHub:

```bash
./upgrade-to-latest-bb-claude-plugins.sh
```

It adds the marketplace if it's missing, refreshes it, installs any plugin you don't have yet and updates the rest. Restart Claude Code (or run `/reload-plugins`) afterwards. Run it again whenever you want the latest versions.

To do it by hand instead, add the marketplace once (user level):

```
/plugin marketplace add belaboros/bb-claude-plugins
```

To install from a local clone instead, start Claude in the clone's root and run `/plugin marketplace add ./`. To edit skills, use `--plugin-dir` instead (see [Develop new skills locally](#develop-new-skills-locally)).

Enable the everywhere plugins at user scope:

```
/plugin install bb-git-workflow@bb-claude-plugins
/plugin install bb-session-tools@bb-claude-plugins
/plugin install bb-security@bb-claude-plugins
```

Enable project-specific plugins only in the project that needs them, by putting this in its `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "bb-claude-plugins": { "source": { "source": "github", "repo": "belaboros/bb-claude-plugins" } }
  },
  "enabledPlugins": { "bb-visual-style@bb-claude-plugins": true }
}
```

Pull updates with `/plugin marketplace update bb-claude-plugins`.

## Branching strategies

Each project chooses once how finished work reaches its main branch, with `/select-branching-strategy`. The choice is saved in `.bb-git-workflow.json`; commit that file. From then on `/finish [commit message]` does the right steps:

| Strategy | What `/finish` does |
|---|---|
| `direct` | commits on main and pushes |
| `local-merge` | commits, merges the branch into main locally and pushes main; deletes a short-lived branch, keeps a permanent one such as `dev` |
| `pr-auto-merge` | commits, opens a pull request, merges it once CI passes and deletes the branch |
| `pr-human-merge` | commits, opens a pull request and stops; after a person has merged it, run `/finish` again to delete the branch |

Started on main, `/finish` creates the branch first if the strategy needs one. Details, config keys and matching GitHub settings: [branching-strategies.md](plugins/bb-git-workflow/references/branching-strategies.md).

`/finish` replaces `/commit-merge`, `/commit-merge-push` (both now `local-merge`) and `/commit-push-pr-merge` (now `pr-auto-merge`), which were removed in version 0.5.0.

## Saving the chat history

`/save-chat-history [name]` always saves the current session. What happens to a session when it ends is a choice per project, made with `/set-default-for-saving-chat-history [true | false | ask]` and stored in `.bb-session-tools.json`; commit that file.

| Default | When a session ends |
|---|---|
| `true` | it is saved without asking |
| `false` | it is not saved, and nothing is asked |
| `ask` (also without the file) | a dialog asks whether to save it |

The plugin has no hook of its own. The default is applied by the `SessionEnd` hook of projects made from [sdd-template-for-monorepo-with-claude](https://github.com/belaboros/sdd-template-for-monorepo-with-claude), which start with `false`.

## Reviewing what a session can access

`/bb-security:review` shows what the current Claude Code session can reach and helps to tighten it:

- the default approach of each settings level (managed, project-local, project, user): deny all + whitelist, or allow all + blacklist
- which folders Bash commands can read or write, tested in the session itself
- warnings if `~/.ssh` or anything else outside the project and the temp folder is accessible
- whether the `bb-*` skills can run with that access, and the smallest exception for each one that can't

It aims for deny all + the minimum whitelist, and changes settings only after you approve the exact change. If the sandbox hides your settings from the session, it gives you a command to run in your own terminal.

`/bb-security:allow-locally-uv [offline]` lets sandboxed commands use uv in the current project only. It adds uv's cache folder, its Python folder (read-only) and the PyPI hosts to `.claude/settings.local.json`; with `offline`, it leaves PyPI out.

`/bb-security:enable-locally-npm` does the same for npm and npx: it adds npm's cache folder and `registry.npmjs.org` to `.claude/settings.local.json`. Run it once in each project that uses npm.

Claude Code doesn't let Claude write its own settings files, so both skills show a command in the chat. Run it in a normal terminal to save the change; it keeps your other settings.

## Develop new skills locally

Try skills straight from the working copy before pushing them to GitHub.

1. **Work on a branch** so `main` stays clean:

   ```bash
   git switch -c <topic>
   ```

2. **Start Claude with the plugins loaded from this folder:**

   ```bash
   claude --plugin-dir ./plugins
   ```

   `--plugin-dir` loads plugins for this session only and installs nothing. Pointed at `plugins/`, it loads every plugin in it. To load just one, pass its folder instead (`--plugin-dir ./plugins/bb-visual-style`). You can repeat the flag.

3. **Edit and retry.** After changing a `SKILL.md` or a script, run `/reload-plugins` in the session and invoke the skill again. You don't need to restart.

   Avoid `/plugin marketplace add <local path>` while you're still changing things: installed plugins are copied into Claude's plugin cache, so edits don't show up until you update the plugin.

4. **Test skills with side effects in a throwaway repo.** Running `/finish` here would push work in progress. Use a scratch repo with a local bare repo as its remote:

   Run this from the root of your clone; `PLUGINS` remembers where the plugins are:

   ```bash
   PLUGINS="$(git rev-parse --show-toplevel)/plugins"
   mkdir -p /tmp/skilltest && cd /tmp/skilltest
   git init -q --bare remote.git && git clone -q remote.git work && cd work
   git commit -q --allow-empty -m init && git push -q -u origin HEAD
   git switch -c feature && echo hi > a.txt
   claude --plugin-dir "$PLUGINS"
   ```

   For `/finish`, first choose a strategy with `/select-branching-strategy`. The `pr-*` strategies need a GitHub repo.

5. **Validate:**

   ```bash
   claude plugin validate .
   ```

6. **Ship.** Bump `version` in each changed plugin's `plugin.json`. Then, back in this repo on your branch, run `claude --plugin-dir ./plugins` and use `/finish`. This repo's strategy is `local-merge`, so it commits, merges into `main` and pushes to GitHub.

7. **Pick up the published version** where it's installed: `/plugin marketplace update bb-claude-plugins`.

## Design styles

The `bb-visual-style` skills save what they extract under `design-styles/`, one folder per style:

| Folder | Filled by | Contents |
|---|---|---|
| `design-styles/webpage-styles/<name>/` | `/extract-color-scheme-and-design-guide-from-webpage` | color scheme, design guide, `style.css`, `sample.html` |
| `design-styles/mock-UI-styles/<name>/` | `/extract-design-guide`, or by hand | design guide with tokens and mock prompt; read by `/create-mock-ui` |
| `design-styles/picture-styles/<name>/` | `/extract-color-scheme` | color scheme with image-generation prompt |
| `design-styles/architectural-diagram-styles/<name>/` | by hand (from a reference diagram) | color scheme, fonts, design guide, `style.css`, `sample.html` / `sample.png`; read by `/create-architecture-diagram-for-user-journey` |

`/create-mock-ui <style> <screen description>` builds a new mock screen (HTML + PNG) in one of the `mock-UI-styles`; `mock-UI-styles/dark-blue-webapp-UI/` is a complete example of a style folder.

`/create-architecture-diagram-for-user-journey <style> <journey>` draws a user journey as one architecture diagram per step (HTML + PNG), all with the same layout, so only the states and the "now" highlight move between steps. Write the journey with the skill's `prompt-template.md`; `architectural-diagram-styles/dark-blue/` is the example style, and its `sample.*` was made from the skill's `examples/sample-prompt.md`.

Name each folder after the look, not the source (e.g. `webpage-styles/creamy-warm`). Each style's README or guide has a ready-to-paste prompt for reusing it.

## Layout

```
.claude-plugin/marketplace.json      # lists the plugins
plugins/<plugin>/
  .claude-plugin/plugin.json         # name, version, description
  skills/<skill>/SKILL.md            # one folder per skill (+ scripts/, references/)
  scripts/                           # helpers shared by the plugin's skills
```

The `bb-visual-style` scripts need [uv](https://docs.astral.sh/uv/) (or Python 3 with Pillow). The web-page capture uses Playwright with its Chromium (`uvx playwright install chromium`) or the local Google Chrome; without either it falls back to reading the HTML and CSS. `save-chat-history` needs only Python 3.
