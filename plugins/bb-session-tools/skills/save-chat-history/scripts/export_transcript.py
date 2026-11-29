#!/usr/bin/env python3
"""Export a Claude Code session transcript (JSONL) to Markdown.

Standard library only. Prints the path of the written file.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

PROJECTS = Path.home() / ".claude" / "projects"
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
MAX_TOOL_CHARS = 1500


def find_transcript(session_id, project_dir):
    if session_id and not session_id.startswith("${"):
        hits = list(PROJECTS.glob(f"*/{session_id}.jsonl"))
        if hits:
            return hits[0]
    # Fallback: newest transcript of this project directory.
    encoded = re.sub(r"[^A-Za-z0-9]", "-", str(Path(project_dir).resolve()))
    candidates = sorted((PROJECTS / encoded).glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
    if not candidates:
        sys.exit(f"No transcript found (session {session_id!r}, project dir {encoded}).")
    return candidates[-1]


def clean(text):
    return REMINDER.sub("", text).strip()


def clip(text):
    text = text.strip()
    return text if len(text) <= MAX_TOOL_CHARS else text[:MAX_TOOL_CHARS] + "\n… (truncated)"


def tool_result_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(c.get("text", "") for c in content if c.get("type") == "text")
    return ""


def render(records, include_tools):
    out = []
    for r in records:
        if r.get("type") not in ("user", "assistant") or r.get("isSidechain") or r.get("isMeta"):
            continue
        msg = r.get("message") or {}
        content = msg.get("content")
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else (content or [])
        parts = []
        for b in blocks:
            kind = b.get("type")
            if kind == "text":
                t = clean(b.get("text", ""))
                if t and not t.startswith("<command-"):
                    parts.append(t)
            elif include_tools and kind == "tool_use":
                args = json.dumps(b.get("input", {}), ensure_ascii=False, indent=2)
                parts.append(f"<details><summary>Tool: {b.get('name')}</summary>\n\n```json\n{clip(args)}\n```\n</details>")
            elif include_tools and kind == "tool_result":
                res = clip(tool_result_text(b.get("content")))
                if res:
                    parts.append(f"<details><summary>Result</summary>\n\n```\n{res}\n```\n</details>")
        if parts:
            who = "User" if msg.get("role") == "user" else "Claude"
            # Tool results arrive as "user" records; don't label them as the user speaking.
            if who == "User" and all(b.get("type") == "tool_result" for b in blocks):
                who = "Tool"
            if out and out[-1][0] == who:
                out[-1][1].extend(parts)
            else:
                out.append((who, parts))
    return [f"### {who}\n\n" + "\n\n".join(parts) for who, parts in out]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session-id", default="")
    ap.add_argument("--project-dir", default=".")
    ap.add_argument("--out-dir", default="doc/sessions")
    ap.add_argument("--slug", default="session")
    ap.add_argument("--include-tools", action="store_true")
    a = ap.parse_args()

    path = find_transcript(a.session_id, a.project_dir)
    session_id = path.stem
    records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    stamps = [r["timestamp"] for r in records if r.get("timestamp")]
    start = dt.datetime.fromisoformat(stamps[0].replace("Z", "+00:00")).astimezone() if stamps else dt.datetime.now()

    out_dir = Path(a.project_dir) / a.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    marker = f"- Session: `{session_id}`"
    existing = [p for p in out_dir.glob("*.md") if marker in p.read_text(encoding="utf-8", errors="ignore")[:2000]]
    slug = re.sub(r"[^a-z0-9]+", "-", a.slug.lower()).strip("-") or "session"
    target = existing[0] if existing else out_dir / f"{start:%Y-%m-%d-%H%M}-{slug}.md"

    header = [
        f"# Session: {a.slug.replace('-', ' ')}",
        "",
        f"- Date: {start:%Y-%m-%d %H:%M}",
        marker,
        f"- Exported: {dt.datetime.now():%Y-%m-%d %H:%M}",
        "",
        "## Transcript",
        "",
    ]
    body = render(records, a.include_tools)
    target.write_text("\n".join(header) + "\n" + "\n\n".join(body) + "\n", encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
