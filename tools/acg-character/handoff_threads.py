"""Inventory project work since an explicit completed handoff. Read local metadata only.

The optional excerpts are for private review. Never copy raw chat text to the repository.
"""
import argparse
import json
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def instant(value):
    time = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if time.tzinfo is None:
        raise ValueError("Use UTC or an explicit time zone")
    return time


def messages(path, since, boundaries=False, through=None):
    with path.open(encoding="utf-8") as log:
        for line in log:
            event = json.loads(line)
            when = instant(event["timestamp"])
            if when <= since or (through is not None and when > through):
                continue
            item = event.get("payload", {})
            if not isinstance(item, dict):
                continue
            if boundaries and event["type"] == "event_msg" and item.get("type") == "task_complete":
                yield "completed", event["timestamp"], str(item.get("turn_id") or "")
            if event["type"] == "event_msg" and item.get("type") == "turn_aborted":
                yield "interruption", event["timestamp"], ""
            if event["type"] != "response_item" or item.get("type") != "message":
                continue
            body = "".join(c.get("text", "") for c in item["content"]).strip()
            if item.get("role") == "user":
                if " ".join(body.split()) == ('<codex_internal_context source="user_goal"> '
                                              'User cleared the goal. </codex_internal_context>'):
                    continue
                if body.startswith(("# AGENTS.md instructions", "<environment_context>",
                                    "<turn_aborted>", "<subagent_notification>",
                                    "Side conversation boundary.", '<codex_internal_context source="goal">')):
                    continue
                kind = "request"
            elif item.get("role") == "assistant" and item.get("phase") == "final_answer":
                kind = "answer"
            else:
                continue
            yield kind, event["timestamp"], body


def inventory(home, root, since, excerpts, boundaries=False, through=None):
    db = home / "state_5.sqlite"
    trouble = 0
    counts = Counter()
    with sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        rows = conn.execute(
            "SELECT id, thread_source, archived, rollout_path FROM threads "
            "WHERE cwd IN (?, ?) AND updated_at >= ? AND thread_source != 'guardian_review' "
            "ORDER BY created_at, id",
            (str(root), "\\\\?\\" + str(root), int(since.timestamp())),
        ).fetchall()
    for ident, source, archived, file in rows:
        path = Path(file.removeprefix("\\\\?\\")).resolve()
        try:
            if not any(path.is_relative_to((home / part).resolve())
                       for part in ("sessions", "archived_sessions")) or path.suffix != ".jsonl":
                raise ValueError("Unexpected rollout path")
            with path.open(encoding="utf-8") as log:
                header = json.loads(next(log, "{}"))
            if header.get("type") != "session_meta" or header["payload"].get("id") != ident:
                raise ValueError("Rollout identity mismatch")
            events = list(messages(path, since, boundaries, through))
        except (OSError, ValueError, KeyError) as exc:
            print(ident, exc, file=sys.stderr)
            trouble += 1
            continue
        if not events:
            continue
        counts[source] += 1
        print(ident, source, "archived" if archived else "current", events[-1][1],
              dict(Counter(kind for kind, _, _ in events)))
        for kind, when, body in events:
            if kind == "completed":
                print(" ", when, kind, body)
            elif excerpts:
                print(" ", when, kind, " ".join(body.split())[:excerpts])
    print("Threads with activity", dict(counts), "unreadable", trouble)
    return int(trouble > 0 or not rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", type=instant, required=True, help="Previous task completion in ISO 8601")
    parser.add_argument("--excerpts", type=int, default=0, help="Show up to N characters per request or answer")
    parser.add_argument("--boundaries", action="store_true", help="Include task completion times and turn IDs")
    parser.add_argument("--through", type=instant, help="Inclusive cutoff for a reproducible review window")
    args = parser.parse_args()
    if args.through is not None and args.through <= args.since:
        parser.error("--through must be later than --since")
    if args.excerpts < 0:
        parser.error("Excerpt length must be nonnegative")
    sys.exit(inventory(Path.home() / ".codex", ROOT, args.since, args.excerpts, args.boundaries, args.through))
