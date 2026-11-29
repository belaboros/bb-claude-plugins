#!/usr/bin/env python3
"""Export a Claude Code session transcript (JSONL) to Markdown.

Keeps the conversation text only: tool calls and tool results are left out.
Each subagent the session started is inlined where it was launched, with its
prompt(s) and replies (again without its tool calls and results).

Standard library only. Prints the path of the written file.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

PROJECTS = Path.home() / ".claude" / "projects"
# Context the harness injects into user messages; not something the user wrote.
REMINDER = re.compile(r"<(system-reminder|ide_opened_file|ide_selection)>.*?</\1>", re.S)
AGENT_TOOLS = {"Agent", "Task"}
HANDBACK_TOOL = "SubagentHandback"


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


def load_jsonl(path):
    records = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return records


def load_subagents(transcript):
    """Map the parent's Agent tool_use id -> (meta, records) of that subagent."""
    folder = transcript.with_suffix("") / "subagents"
    agents = {}
    for meta_path in folder.glob("agent-*.meta.json"):
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        log = meta_path.with_name(meta_path.name.replace(".meta.json", ".jsonl"))
        if meta.get("toolUseId") and log.exists():
            agents[meta["toolUseId"]] = (meta, load_jsonl(log))
    return agents


def clean(text):
    return REMINDER.sub("", text).strip()


COMMAND_NAME = re.compile(r"<command-name>(.*?)</command-name>", re.S)
COMMAND_ARGS = re.compile(r"<command-args>(.*?)</command-args>", re.S)


def as_command(text):
    """Show a typed slash command as `/name args`; None when the text is not one."""
    name = COMMAND_NAME.search(text) if text.startswith("<command-") else None
    if not name or name.group(1).strip() == "/clear":
        return None
    args = COMMAND_ARGS.search(text)
    return f"`{name.group(1).strip()}` {args.group(1).strip() if args else ''}".strip()


def is_noise(text):
    return not text or text.startswith(("<command-", "<local-command-", "<task-notification>"))


def turns(records, subagents, depth=0):
    """Yield (speaker, text) pairs; speaker None means a pre-rendered subagent block."""
    for r in records:
        if r.get("type") not in ("user", "assistant") or r.get("isMeta"):
            continue
        if (r.get("origin") or {}).get("kind") == "task-notification":
            continue
        msg = r.get("message") or {}
        content = msg.get("content")
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else (content or [])
        speaker = "User" if msg.get("role") == "user" else "Claude"
        for b in blocks:
            kind = b.get("type")
            if kind == "text":
                t = clean(b.get("text", ""))
                t = as_command(t) or t
                if not is_noise(t):
                    yield speaker, t
            elif kind == "tool_use" and b.get("name") == HANDBACK_TOOL:
                # A subagent's final report is sent through this tool.
                t = clean(str((b.get("input") or {}).get("message", "")))
                if t:
                    yield speaker, t
            elif kind == "tool_use" and b.get("name") in AGENT_TOOLS and b.get("id") in subagents:
                yield None, render_subagent(b, *subagents.pop(b["id"]), subagents, depth + 1)


def render_subagent(call, meta, records, subagents, depth):
    args = call.get("input") or {}
    kind = meta.get("agentType") or args.get("subagent_type") or "agent"
    title = meta.get("description") or args.get("description") or ""
    head = f"**Subagent `{kind}`**" + (f" — {title}" if title else "")
    body = []
    for speaker, text in turns(records, subagents, depth):
        if speaker is None:
            body.append(text)
        else:
            label = "Prompt" if speaker == "User" else "Reply"
            body.append(f"**{label}:**\n\n{text}")
    inner = "\n\n".join(body) or "_(no messages recorded)_"
    quoted = "\n".join(("> " + line).rstrip() for line in inner.splitlines())
    return f"> {head}\n>\n{quoted}"


def render(records, subagents):
    out = []  # [(speaker, [parts])]; consecutive parts of one speaker are merged
    for speaker, text in turns(records, subagents):
        who = speaker or "Claude"
        if out and out[-1][0] == who:
            out[-1][1].append(text)
        else:
            out.append((who, [text]))
    return [f"### {who}\n\n" + "\n\n".join(parts) for who, parts in out]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session-id", default="")
    ap.add_argument("--project-dir", default=".")
    ap.add_argument("--out-dir", default="docs/sessions")
    ap.add_argument("--name", default="", help="optional name, added to the file name")
    a = ap.parse_args()

    path = find_transcript(a.session_id, a.project_dir)
    session_id = path.stem
    id8 = session_id[:8]
    records = load_jsonl(path)
    stamps = [r["timestamp"] for r in records if r.get("timestamp")]
    start = dt.datetime.fromisoformat(stamps[0].replace("Z", "+00:00")).astimezone() if stamps else dt.datetime.now()

    name = re.sub(r"[^a-z0-9]+", "-", a.name.lower()).strip("-")
    out_dir = Path(a.project_dir) / a.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{start:%Y%m%d-%H%M%S}{'-' + name if name else ''}-{id8}.md"
    # Saving the same session again replaces its earlier file, even under another name.
    for old in out_dir.glob(f"*-{id8}.md"):
        if old != target:
            old.unlink()

    header = [
        f"# Session{': ' + a.name.strip() if a.name.strip() else ''}",
        "",
        f"- Date: {start:%Y-%m-%d %H:%M:%S}",
        f"- Session: `{session_id}`",
        f"- Exported: {dt.datetime.now():%Y-%m-%d %H:%M:%S}",
        "",
        "## Transcript",
        "",
    ]
    body = render(records, load_subagents(path))
    target.write_text("\n".join(header) + "\n" + "\n\n".join(body) + "\n", encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
