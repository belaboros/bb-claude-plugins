# bb-claude-plugins

A Claude Code plugin marketplace. See README.md for the layout and install steps.

## Adding or changing a skill

- Group skills into plugins by *where they are needed*, so a project can enable only what it uses: put a skill that every project needs into an existing general plugin, and a niche one into its own plugin (or a matching topic plugin).
- New plugin: create `plugins/<name>/.claude-plugin/plugin.json` and add an entry to `.claude-plugin/marketplace.json`.
- Skill = `plugins/<plugin>/skills/<skill-name>/SKILL.md`; the folder name equals the `name` in the frontmatter.
- The `description` decides when Claude loads the skill: say what it does and when to use it.
- Skills with side effects (commits, pushes, sending things) get `disable-model-invocation: true`, so they run only when typed.
- Reference bundled files with `${CLAUDE_SKILL_DIR}` (the skill's folder) or `${CLAUDE_PLUGIN_ROOT}` (the plugin's folder), never absolute paths.
- Scripts: Python standard library where possible; otherwise declare dependencies inline (PEP 723) so `uv run` works.
- Bump the plugin's `version` in `plugin.json` when changing it, so installs pick up the update.
- Run `claude plugin validate .` before committing.
