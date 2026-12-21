#!/usr/bin/env python3
"""Report what this Claude Code session can access, as Markdown.

Read-only: asks the OS whether paths are accessible, never opens a file under
~/.ssh, and prints only permission and sandbox settings (no env values).
The one thing it writes is a throwaway page in the temp folder for --browser.

The path checks cover Bash commands, because that is how this script runs.
Claude's Read/Edit tools follow the permission rules instead; for those, the
report only says what the settings imply.

Standard library only.
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HOME = Path.home()
CONFIG = Path(os.environ.get("CLAUDE_CONFIG_DIR") or HOME / ".claude")
MANAGED = {
    "Darwin": Path("/Library/Application Support/ClaudeCode"),
    "Windows": Path("C:/Program Files/ClaudeCode"),
}.get(platform.system(), Path("/etc/claude-code"))
SANDBOXED = bool(os.environ.get("SANDBOX_RUNTIME"))

# Checked one by one, because a blocked home folder can't be listed.
HOME_PATHS = """Desktop Documents Downloads Library Movies Music Pictures Public
.ssh .aws .azure .gnupg .kube .docker .config .config/gh .config/gcloud .netrc .npmrc .git-credentials
.cache .cache/uv .cache/pre-commit .npm .local .zsh_history .bash_history .gitconfig .config/git
.claude .claude.json .claude/settings.json .claude/projects .claude/plugins .claude/skills""".split()
OUTSIDE_ROOTS = ["/Users", "/home", "/root", "/Volumes", "/mnt", "/media", "/srv"]
SYSTEM_PATHS = ["/usr", "/etc", "/opt", "/Applications", "/Library", "/var"]
SECRETS = [".ssh", ".aws", ".azure", ".gnupg", ".kube", ".docker", ".config/gh", ".config/gcloud",
           ".netrc", ".npmrc", ".git-credentials"]
# Reading these is expected: git and the installed plugins need them.
EXPECTED_READ = [".gitconfig", ".config/git", ".claude/plugins", ".claude/skills"]


# Commands that execute code from the project folder.
RUNNERS = r"(npm|npx|pnpm|yarn|bun|node|deno|python3?|uv|uvx|pytest|make|just|cargo|go|mvn|gradle|\./|bash|sh|zsh)( |$|(?<=/))"

# --- small helpers ---------------------------------------------------------

def short(path):
    path = str(path)
    home = str(HOME)
    return "~" + path[len(home):] if path == home or path.startswith(home + os.sep) else path


def real(path):
    return Path(os.path.realpath(path))


def inside(path, parent):
    path, parent = real(path), real(parent)
    return path == parent or parent in path.parents


def children(path):
    try:
        return sorted(Path(path).iterdir())
    except OSError:
        return []


def access(path):
    """'', 'read', 'write' or 'read+write' for this process. Opens no file."""
    path = Path(path)
    if not os.path.lexists(path):
        return ""
    r, w = os.access(path, os.R_OK), os.access(path, os.W_OK)
    if path.is_dir() and r and SANDBOXED and platform.system() == "Linux" and not children(path):
        return ""  # the Linux sandbox hides a folder by mounting an empty one over it
    return "+".join(n for n, ok in (("read", r), ("write", w)) if ok)


def run(cmd, timeout=20, **kw):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, "", str(e)


def dig(data, dotted, default=None):
    for key in dotted.split("."):
        if not isinstance(data, dict) or key not in data:
            return default
        data = data[key]
    return data


def as_list(value):
    return value if isinstance(value, list) else []


# --- settings --------------------------------------------------------------

class Level:
    """One settings level. state: loaded, missing, blocked or invalid."""

    def __init__(self, name, path):
        self.name, self.path, self.data = name, path, {}
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("not an object")
            self.data, self.state = data, "loaded"
        except FileNotFoundError:
            self.state = "missing"
        except OSError:
            self.state = "blocked"
        except ValueError:
            self.state = "invalid"

    def list(self, key):
        return as_list(dig(self.data, key))


def load_levels(project):
    """Highest precedence first."""
    dropins = [p for p in children(MANAGED / "managed-settings.d") if p.suffix == ".json"]
    managed = [Level("managed", p) for p in [*reversed(dropins), MANAGED / "managed-settings.json"]]
    return managed + [
        Level("project-local", project / ".claude/settings.local.json"),
        Level("project", project / ".claude/settings.json"),
        Level("user", CONFIG / "settings.json"),
    ]


def first(levels, key, default=None):
    for lv in levels:
        value = dig(lv.data, key)
        if value is not None:
            return value
    return default


def merged(levels, key):
    return list(dict.fromkeys(str(v) for lv in levels for v in lv.list(key)))


def any_true(levels, key):
    return any(dig(lv.data, key) is True for lv in levels)


def sandbox_path(entry, level, project):
    """Resolve a sandbox.filesystem entry; relative ones depend on the level."""
    entry = re.sub(r"/\*\*?$", "", entry) or "/"
    if entry == "~" or entry.startswith("~/"):
        return HOME / entry[2:]
    if entry.startswith("/"):
        return Path("/" + entry.lstrip("/"))
    return (CONFIG if level.name == "user" else project) / entry


def denies_home(levels, project):
    return any(inside(HOME, sandbox_path(str(e), lv, project))
               for lv in levels for e in lv.list("sandbox.filesystem.denyRead"))


def approach(levels, project, whole):
    """(Bash reads, Bash writes, file tools). `whole`: judge the merged settings,
    so that an absent key means Claude Code's default instead of 'not set here'."""
    unset = None if whole else "not set here"
    sandbox = first(levels, "sandbox.enabled")
    block_r = any_true(levels, "permissions.blockReadsOutsideWorkingDirectories")
    block_w = any_true(levels, "permissions.blockWritesOutsideWorkingDirectories")
    deny_read = merged(levels, "sandbox.filesystem.denyRead")
    rules = merged(levels, "permissions.deny")
    file_rules = [r for r in rules if re.match(r"(Read|Edit|Write)\b", r)]

    if whole and (not sandbox or first(levels, "sandbox.filesystem.disabled")):
        reads = writes = "**allow all** (no filesystem sandbox)"
    else:
        if block_r:
            reads = "**deny all + whitelist** (outside reads blocked)"
        elif denies_home(levels, project):
            reads = "**deny home + whitelist** (`denyRead` covers the home folder)"
        elif deny_read:
            reads = f"**allow all + blacklist** ({len(deny_read)} `denyRead`)"
        else:
            reads = unset or "**allow all + blacklist** (only the built-in credential list)"
        extra = len(merged(levels, "sandbox.filesystem.allowWrite"))
        if whole or sandbox or extra:
            writes = f"**deny all + whitelist** (project, temp folder, {extra} `allowWrite`)"
        else:
            writes = unset
        if sandbox is False:
            reads = writes = "**allow all** (sandbox turned off here)"

    if block_r and block_w:
        tools = "**deny all + whitelist**"
    elif block_r or block_w:
        tools = f"**partly**: outside {'reads' if block_r else 'writes'} blocked, " \
                f"{'writes' if block_r else 'reads'} not"
    elif file_rules:
        tools = f"**allow or ask + blacklist** ({len(file_rules)} deny rules)"
    else:
        tools = unset or "**allow or ask** (depends on the permission mode)"
    return reads, writes, tools


def settings_findings(levels):
    """(severity, text) for risky or ineffective settings."""
    out = []
    add = lambda sev, text: out.append((sev, text))  # noqa: E731
    if not first(levels, "sandbox.enabled"):
        add("HIGH", "`sandbox.enabled` isn't on: Bash commands can read and change everything your account can.")
    else:
        if first(levels, "sandbox.filesystem.disabled"):
            add("HIGH", "`sandbox.filesystem.disabled` turns the filesystem part of the sandbox off.")
        if first(levels, "sandbox.allowUnsandboxedCommands", True):
            add("MEDIUM", "`sandbox.allowUnsandboxedCommands` isn't `false`: Claude may retry a command outside the sandbox.")
        if not first(levels, "sandbox.failIfUnavailable", False):
            add("MEDIUM", "`sandbox.failIfUnavailable` isn't `true`: if the sandbox can't start, commands run without it.")
        if first(levels, "sandbox.credentials.preset") == "none":
            add("HIGH", "`sandbox.credentials.preset` is `none`: `~/.ssh` and other credential folders aren't hidden.")
    if not any_true(levels, "permissions.blockReadsOutsideWorkingDirectories"):
        add("MEDIUM", "`permissions.blockReadsOutsideWorkingDirectories` isn't `true`: Claude's Read tool isn't limited to the project.")
    if not any_true(levels, "permissions.blockWritesOutsideWorkingDirectories"):
        add("MEDIUM", "`permissions.blockWritesOutsideWorkingDirectories` isn't `true`: Claude's Edit and Write tools aren't limited to the project.")
    if first(levels, "permissions.defaultMode") == "bypassPermissions":
        add("HIGH", "`permissions.defaultMode` is `bypassPermissions`: nearly nothing is asked.")
    excluded = merged(levels, "sandbox.excludedCommands")
    allow = merged(levels, "permissions.allow")
    for cmd in excluded:
        if re.match(RUNNERS, cmd):
            asks = f"Bash({cmd})" not in allow
            add("MEDIUM" if asks else "HIGH",
                f"`{cmd}` runs outside the sandbox{'' if asks else ' and without a prompt (allow rule)'}. It executes files "
                "that Claude can edit in the project, so it can reach everything your account can, including `~/.ssh`.")
    if excluded:
        add("INFO", "`sandbox.excludedCommands` run outside the sandbox: " + ", ".join(f"`{e}`" for e in excluded)
            + ". Keep only what is needed.")
    if "*" in merged(levels, "sandbox.network.allowedDomains"):
        add("MEDIUM", "`sandbox.network.allowedDomains` contains `*`: commands can send data to any host.")
    for lv in levels:
        for d in lv.list("permissions.additionalDirectories"):
            add("MEDIUM", f"`permissions.additionalDirectories` ({lv.name}) opens `{d}` for reading and editing.")
        for rule in lv.list("permissions.allow"):
            if re.fullmatch(r"Bash(\((\*|:\*)\))?|Bash\((sudo|bash|sh|zsh|python3?|node|eval)( |:)\*\)", str(rule)):
                add("MEDIUM", f"Allow rule `{rule}` ({lv.name}) lets arbitrary code run without asking.")
        for kind in ("allow", "ask", "deny"):
            for rule in lv.list(f"permissions.{kind}"):
                if re.match(r"(Read|Edit|Write)\(/(Users|home|etc|private|tmp|var|Volumes)\b", str(rule)):
                    add("HIGH" if kind == "deny" else "MEDIUM",
                        f"{kind.capitalize()} rule `{rule}` ({lv.name}) isn't absolute: a single `/` is relative to the "
                        "settings file's base folder. Use `//` or `~/`.")
    return out


# --- what Bash commands can reach ------------------------------------------

def ssh_status():
    """(severity, text) for ~/.ssh, from names and access checks only."""
    ssh = HOME / ".ssh"
    if not os.path.lexists(ssh):
        return "OK", "`~/.ssh` doesn't exist (or is hidden completely)."
    names = {p.name for p in children(ssh)} | {"id_rsa", "id_ed25519", "id_ecdsa", "id_dsa", "config"}
    harmless = re.compile(r"known_hosts.*|allowed_signers|.*\.pub")
    private = sorted(n for n in names if not harmless.fullmatch(n)
                     and os.path.lexists(ssh / n) and os.access(ssh / n, os.R_OK))
    if private:
        return "HIGH", f"Bash commands can read {len(private)} non-public item(s) in `~/.ssh`, which may include private keys."
    if SANDBOXED and platform.system() == "Linux":
        return "OK", "Bash commands see no private files in `~/.ssh`."
    if os.access(ssh, os.W_OK):
        return "HIGH", "Bash commands can write to `~/.ssh`."
    if os.access(ssh, os.R_OK):
        return "MEDIUM", "Bash commands can list `~/.ssh`, but no private file in it is readable."
    return "OK", "Bash commands can't read `~/.ssh`."


def probe(project, tmp, levels, also):
    """Accessible paths as {path: access}, split into allowed, outside and system."""
    allowed = {project: access(project), tmp: access(tmp)}
    todo = [HOME, *children(HOME), *(HOME / p for p in HOME_PATHS), Path("/tmp")]
    for parent in project.parents if inside(project, HOME) else [project.parent]:
        if parent in (Path("/"), real(HOME)):
            break
        todo += [parent, *children(parent)]
    for root in OUTSIDE_ROOTS:
        todo += [Path(root), *children(root)]
    for lv in levels:
        for key in ("allowRead", "allowWrite"):
            todo += [sandbox_path(str(e), lv, project) for e in lv.list(f"sandbox.filesystem.{key}")]
        todo += [sandbox_path(str(e), lv, project) for e in lv.list("permissions.additionalDirectories")]
    todo += [Path(os.path.expanduser(p)) for p in also]

    outside, seen = {}, set()
    for path in todo:
        if real(path) in seen or inside(path, project) or inside(path, tmp):
            continue
        seen.add(real(path))
        got = access(path)
        if got:
            outside[path] = got
    system = {Path(p): access(p) for p in SYSTEM_PATHS if access(p)}
    return allowed, outside, system


def outside_severity(path, got):
    rel = short(path)[2:] if short(path).startswith("~/") else None
    if rel == ".ssh":
        return None  # reported on its own
    if rel in SECRETS or path == HOME or ("write" in got and rel in (".claude", ".claude/settings.json")):
        return "HIGH"  # writable settings: a command could loosen its own limits
    if "write" not in got and rel in EXPECTED_READ:
        return "INFO"
    if "write" not in got and str(path) in (*OUTSIDE_ROOTS, "/tmp"):
        return "INFO"
    return "MEDIUM"


# --- can the bb-* skills run? ----------------------------------------------

def find_plugins():
    """{plugin: folder}, next to this plugin: a clone, or the plugin cache (<plugin>/<version>/)."""
    me = Path(__file__).resolve().parents[3]
    if me.name == "bb-security":
        return {p.name: p for p in children(me.parent) if p.name.startswith("bb-") and p.is_dir()}
    found = {}
    for plugin in children(me.parent.parent):
        versions = [v for v in children(plugin) if (v / "skills").is_dir()]
        if plugin.name.startswith("bb-") and versions:
            found[plugin.name] = max(versions, key=lambda v: [int(n) for n in re.findall(r"\d+", v.name)])
    return found


def check(ok, text, fix=""):
    """ok=None means not tested."""
    return (None if ok is None else bool(ok), text, fix)


def git_checks(project):
    if not shutil.which("git"):
        return [check(False, "`git` isn't on the PATH")]
    code, common, _ = run(["git", "-C", str(project), "rev-parse", "--git-common-dir"])
    if code:
        return [check(False, "this folder isn't a git repository, or git can't read it")]
    gitdir = (project / common).resolve()
    writable = all(os.access(gitdir / p, os.W_OK) for p in ("", "objects", "refs"))
    who = run(["git", "-C", str(project), "config", "user.email"])[1]
    return [check(writable, "the `.git` folder is writable", "let the sandbox write to the repository's `.git` folder"),
            check(who, "git knows the commit author", "make `~/.gitconfig` readable, or set `user.email` in this repository")]


def push_check(project):
    common = run(["git", "-C", str(project), "rev-parse", "--git-common-dir"])[1]
    if not common or os.access((project / common).resolve() / "config", os.W_OK):
        return []
    return [check(None, "`.git/config` is read-only here, so `git push -u` can't save the upstream unless "
                        "`git push` runs outside the sandbox (`sandbox.excludedCommands`)")]


def visual_checks(plugin, tmp, browser):
    out = [check(bool(shutil.which("uv")), "`uv` is on the PATH", "install uv")]
    if not out[0][0]:
        return out, []
    palette = plugin / "scripts/palette.py"
    code, _, err = run(["uv", "run", "--offline", str(palette), "--help"], 60, cwd=tmp)
    out.append(check(code == 0, "`uv` can run the image script offline",
                     "its packages aren't downloaded yet; allow PyPI with `/bb-security:allow-locally-uv`"
                     if "network was disabled" in err else "run `/bb-security:allow-locally-uv`"))
    if code:
        return out, [check(None, "browser not tested, because the `uv` check failed")]
    if not browser:
        return out, [check(None, "browser not tested (run with `--browser`)")]
    with tempfile.TemporaryDirectory(dir=tmp) as d:
        page = Path(d) / "page.html"
        page.write_text("<div class='screen'>test</div>", encoding="utf-8")
        code, _, _ = run(["uv", "run", "--offline", str(plugin / "scripts/screenshot_mock.py"), str(page)], 90, cwd=d)
    return out, [check(code == 0, "a browser can take a screenshot",
                       "install Chromium (`uvx playwright install chromium`); if it is installed, the sandbox blocks it")]


def skill_report(project, tmp, session_id, browser):
    """Rows (plugin, skill, checks)."""
    project_ok = check(os.access(project, os.W_OK), "the project is writable")
    tmp_ok = check(os.access(tmp, os.W_OK), "the temp folder is writable", "set `TMPDIR` to a writable folder")
    rows = []
    for name, folder in find_plugins().items():
        skills = [p.parent.name for p in sorted(folder.glob("skills/*/SKILL.md"))]
        git = git_checks(project) if name == "bb-git-workflow" else []
        base, shots = visual_checks(folder, tmp, browser) if name == "bb-visual-style" else ([], [])
        for skill in skills:
            checks = [project_ok]
            if name == "bb-security":
                checks = []
            elif name == "bb-git-workflow":
                checks += git if skill != "select-branching-strategy" else []
                checks += [tmp_ok] if skill == "finish" else []
                checks += push_check(project) if skill in ("finish", "commit-push") else []
            elif skill == "save-chat-history":
                own = CONFIG / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(project))
                file = own / f"{session_id}.jsonl"
                found = os.access(file, os.R_OK) if session_id else os.access(own, os.R_OK)
                checks.append(check(found, "this session's transcript is readable",
                                    f"add only this project's folder, `{short(own)}`, to `sandbox.filesystem.allowRead`"))
            elif name == "bb-visual-style":
                checks += base
                checks += shots if skill.startswith("create-") or "webpage" in skill else []
            elif name != "bb-session-tools":
                checks.append(check(None, "this script knows no requirements for this plugin; read its SKILL.md"))
            rows.append((name, skill, checks))
    return rows


# --- report ----------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project-dir", default=".")
    ap.add_argument("--session-id", default="")
    ap.add_argument("--also", action="append", default=[], metavar="PATH", help="another path to check (repeatable)")
    ap.add_argument("--browser", action="store_true", help="also test taking a screenshot")
    ap.add_argument("--settings-only", action="store_true", help="only the settings part (for running outside the sandbox)")
    a = ap.parse_args()
    project = Path(a.project_dir).resolve()
    session_id = "" if a.session_id.startswith("$") else a.session_id
    tmp = Path(tempfile.gettempdir())
    levels = load_levels(project)
    blocked = [lv for lv in levels if lv.state in ("blocked", "invalid")]
    findings = []

    print("# Access review\n")
    print(f"- Project: `{short(project)}`\n- Temp folder: `{tmp}`")
    if not a.settings_only:
        print(f"- This command ran in Claude Code's sandbox: **{'yes' if SANDBOXED else 'no'}**")

    print("\n## Default approach per settings level\n")
    print("| Level | File | Bash reads | Bash writes | Read/Edit tools |\n|---|---|---|---|---|")
    for lv in levels:
        cells = approach([lv], project, False) if lv.state == "loaded" else {
            "missing": ("no file", "", ""), "blocked": ("**unknown: file not readable**", "", ""),
            "invalid": ("**unknown: invalid JSON**", "", "")}[lv.state]
        print(f"| {lv.name} | `{short(lv.path)}` | " + " | ".join(cells) + " |")
    if blocked:
        print("| **merged** | | unknown, because a level is unknown | | |")
    else:
        print("| **merged** | | " + " | ".join(approach(levels, project, True)) + " |")
        findings += settings_findings(levels)
    print("\nNot visible here: command-line flags (`--settings`, `--add-dir`, `--permission-mode`), `/add-dir`, "
          "and managed settings delivered by a server, MDM or the registry.")

    print("\n### Relevant settings\n")
    for lv in levels:
        if lv.state == "loaded":
            keep = {k: lv.data[k] for k in ("permissions", "sandbox") if k in lv.data}
            print(f"`{short(lv.path)}`:\n\n```json\n{json.dumps(keep, indent=2)}\n```\n")

    if not a.settings_only:
        allowed, outside, system = probe(project, tmp, levels, a.also)
        print("## What Bash commands can reach (tested)\n\n| Path | Access | Rating |\n|---|---|---|")
        grouped = {}
        for path, got in allowed.items():
            print(f"| `{short(path)}` | {got or 'none'} | expected |")
        for path, got in sorted(outside.items()):
            sev = outside_severity(path, got)
            print(f"| `{short(path)}` | {got} | {sev or 'see findings'} |")
            if sev in ("HIGH", "MEDIUM"):
                grouped.setdefault((sev, got), []).append(f"`{short(path)}`")
        for path, got in system.items():
            print(f"| `{path}` | {got} | system folder |")
        print("\nOnly the top levels of the home folder, the project's parent folders, mounted disks, known credential "
              "and tool folders, and paths named in the settings are tested. Unlisted paths are unknown, not blocked.")
        findings += [(sev, f"Outside the project and temp folder, Bash commands have {got} access to: {', '.join(paths)}.")
                     for (sev, got), paths in grouped.items()]
        findings.append(ssh_status())

    print("\n## Findings\n")
    if blocked:
        print("- **UNKNOWN**: not readable from here: " + ", ".join(f"`{short(lv.path)}`" for lv in blocked)
              + ". The settings weren't judged.")
    order = ["HIGH", "MEDIUM", "INFO", "OK"]
    for sev, text in sorted(findings, key=lambda f: order.index(f[0])):
        print(f"- **{sev}**: {text}")
    if not blocked and not findings:
        print("None.")

    if a.settings_only:
        return
    print("\n## Can the bb-* skills run?\n\n| Skill | Local checks | Problem and fix |\n|---|---|---|")
    rows = skill_report(project, tmp, session_id, a.browser)
    for plugin, skill, checks in rows:
        failed = [c for c in checks if c[0] is False]
        unknown = [c for c in checks if c[0] is None]
        state = "**fail**" if failed else "unknown" if unknown else "ok"
        notes = [f"not true: {t}" + (f" → {fix}" if fix else "") for _, t, fix in failed] + [c[1] for c in unknown]
        print(f"| `{plugin}:{skill}` | {state} | {'; '.join(notes)} |")
    if len({r[0] for r in rows}) <= 1:
        print("\nNo other bb-* plugin was found next to this one.")
    print("\nNot covered: GitHub access (`git fetch`, `git push`, `gh`). Test each as a Bash call of its own.")


if __name__ == "__main__":
    main()
