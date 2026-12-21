#!/usr/bin/env python3
"""Work out the sandbox exceptions npm needs in a project's .claude/settings.local.json.

Prints the entries to add and the command that saves them. Changes nothing without
--apply. Claude Code protects its settings files, so the user runs that command in a
normal terminal.

Standard library only.
"""
import argparse
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
REGISTRY = "registry.npmjs.org"


def output(*cmd, cwd=None):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=True, cwd=cwd).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def npm_config(key, project):
    value = output("npm", "config", "get", key, cwd=project)
    if not value:
        sys.exit(f"error: `npm config get {key}` failed. Is npm installed and on the PATH?")
    return value


def npm_cache(project):
    path = Path(os.path.realpath(project / npm_config("cache", project)))
    if path == Path(os.path.realpath(HOME / ".npm")):
        return path
    # The project's own .npmrc can set this folder, so it must not open anything but an npm cache.
    if path in (HOME, *HOME.parents, *project.parents) or not (
            path.is_relative_to(project) or (path / "_cacache").is_dir()):
        sys.exit(f"error: npm's cache folder is set to {path}, which doesn't look like an npm cache. "
                 "Check `cache` in the .npmrc files and npm_config_cache. If the folder is right but new, "
                 "run `npm cache verify` in a normal terminal first.")
    return path


def entry(path):
    return f"~/{path.relative_to(HOME).as_posix()}" if path.is_relative_to(HOME) else str(path)


def add(data, dotted, values):
    """Append missing values to the list at a dotted key. Returns what was added."""
    *parents, last = dotted.split(".")
    for key in parents:
        data = data.setdefault(key, {})
        if not isinstance(data, dict):
            sys.exit(f"error: `{key}` in the settings file isn't an object")
    items = data.get(last, [])
    if not isinstance(items, list):
        sys.exit(f"error: `{dotted}` in the settings file isn't a list")
    new = [v for v in values if v not in items]
    if new:
        data[last] = items + new
    return new


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true", help="write the file")
    a = ap.parse_args()

    project = Path(output("git", "rev-parse", "--show-toplevel") or os.getcwd()).resolve()
    file = project / ".claude/settings.local.json"
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except FileNotFoundError:
        data = {}
    except (OSError, ValueError) as e:
        sys.exit(f"error: can't use {file}: {e}")
    if not isinstance(data, dict):
        sys.exit(f"error: {file} isn't a JSON object")

    cache = npm_cache(project)
    folders = [] if cache.is_relative_to(project) else [entry(cache)]
    wanted = {
        "sandbox.filesystem.allowRead": folders,
        "sandbox.filesystem.allowWrite": folders,
        "sandbox.network.allowedDomains": [REGISTRY],
    }
    added = {key: new for key, values in wanted.items() if values and (new := add(data, key, values))}

    print(f"File: {file}")
    if REGISTRY not in npm_config("registry", project):
        print("Note: npm is set to another registry here. Its host is not added; allow it yourself if you trust it.")
    if not added:
        print("Nothing to add: it already has every exception npm needs.")
        return
    for key, new in added.items():
        print(f"Add to {key}: {', '.join(new)}")
    if not a.apply:
        command = ["python3", "-I", os.path.abspath(__file__), "--apply"]
        print(f"\nTo save, run this in a normal terminal:\n\ncd {shlex.quote(str(project))} && {shlex.join(command)}")
        return
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    try:
        file.parent.mkdir(exist_ok=True)
        file.write_text(text, encoding="utf-8")
    except OSError as e:
        sys.exit(f"error: can't write the file: {e}\nIn Claude Code's sandbox this is expected. Run it in a normal terminal.")
    print("Written.")


if __name__ == "__main__":
    main()
