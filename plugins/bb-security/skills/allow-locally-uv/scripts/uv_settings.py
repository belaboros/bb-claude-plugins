#!/usr/bin/env python3
"""Work out the sandbox exceptions uv needs in a project's .claude/settings.local.json.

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
PYPI = ["pypi.org", "files.pythonhosted.org"]


def output(*cmd, cwd=None):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=True, cwd=cwd).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def uv_dir(kind, project):
    path = output("uv", kind, "dir", "--color", "never", cwd=project)
    if not path:
        sys.exit(f"error: `uv {kind} dir` failed. Is uv installed and on the PATH?")
    path = Path(os.path.abspath(project / path))
    # A misconfigured uv folder must not open the home folder or the disk.
    if path in (HOME, *HOME.parents, *project.parents):
        sys.exit(f"error: uv's {kind} folder is {path}, which is too broad to allow. Check UV_CACHE_DIR, "
                 "UV_PYTHON_INSTALL_DIR and uv.toml.")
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
    ap.add_argument("--offline", action="store_true", help="leave out PyPI: only packages that are already cached")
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

    cache, python = uv_dir("cache", project), uv_dir("python", project)
    outside = [p for p in (cache, python) if not p.is_relative_to(project)]
    wanted = {
        "sandbox.filesystem.allowRead": [entry(p) for p in outside],
        "sandbox.filesystem.allowWrite": [entry(p) for p in outside if p == cache],
        "sandbox.network.allowedDomains": [] if a.offline else PYPI,
    }
    added = {key: new for key, values in wanted.items() if values and (new := add(data, key, values))}

    print(f"File: {file}")
    if not added:
        print("Nothing to add: it already has every exception uv needs.")
        return
    for key, new in added.items():
        print(f"Add to {key}: {', '.join(new)}")
    if not a.apply:
        command = ["python3", "-I", os.path.abspath(__file__), *(["--offline"] if a.offline else []), "--apply"]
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
