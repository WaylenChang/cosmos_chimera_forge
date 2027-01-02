"""Inventory project work since an explicit completed handoff. Read local metadata only.

The optional excerpts are for private review. Never copy raw chat text to the repository.
"""
import argparse
import json
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def instant(value):
    time = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if time.tzinfo is None:
        raise ValueError("Use UTC or an explicit time zone")
    return time


def messages(path, since, boundaries=False, through=None, starts=False):
    with path.open(encoding="utf-8") as log:
        for line in log:
            event = json.loads(line)
            if event["type"] == "session_meta":
                continue
            when = instant(event["timestamp"])
            if (since is not None and when <= since) or (through is not None and when > through):
                continue
            item = event.get("payload", {})
            if not isinstance(item, dict):
                continue
            if starts and event["type"] == "event_msg" and item.get("type") == "task_started":
                yield "started", event["timestamp"], str(item.get("turn_id") or "")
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


def verified_log(home, ident, file):
    path = Path(file.removeprefix("\\\\?\\")).resolve()
    if not any(path.is_relative_to((home / part).resolve())
               for part in ("sessions", "archived_sessions")) or path.suffix != ".jsonl":
        raise ValueError("Unexpected rollout path")
    with path.open(encoding="utf-8") as log:
        header = json.loads(next(log, "{}"))
    if header.get("type") != "session_meta" or header["payload"].get("id") != ident:
        raise ValueError("Rollout identity mismatch")
    return path


def project_logs(home, root, ident, file):
    """Follow earlier same-thread segments when the database points to a continuation."""
    current = verified_log(home, ident, file)

    def metadata(path):
        with path.open(encoding="utf8") as stream:
            meta = json.loads(next(stream))["payload"]
        if meta.get("cwd") and Path(meta["cwd"].removeprefix("\\\\?\\")).resolve() != root.resolve():
            raise ValueError("Rollout project mismatch")
        return meta

    meta = metadata(current)
    base = meta.get("history_base") or {}
    if base.get("thread_id") != ident:
        return [current]
    # Never follow another project's fork or use an unverified filename as identity.
    paths = {current}
    for folder in ("sessions", "archived_sessions"):
        for candidate in (home / folder).rglob("rollout-*.jsonl"):
            if not (candidate.stem.endswith("-" + ident) or "-" + ident + "_" in candidate.stem):
                continue
            path = verified_log(home, ident, str(candidate))
            if path != current and path.name < current.name:
                metadata(path)
                paths.add(path)
    if not any((metadata(p).get("history_base") or {}).get("thread_id") != ident for p in paths):
        raise ValueError("Missing first segment for resumed thread")
    return sorted(paths, key=lambda p: p.name)


def thread_events(paths, since, boundaries=False, through=None, starts=False):
    # Collapse identical events copied across logs. Duplicates within one log
    # must remain visible so the completion check can reject ambiguity.
    seen = set()
    events = []
    for path in paths:
        rows = [event for event in messages(path, since, boundaries, through, starts) if event not in seen]
        events.extend(rows)
        seen.update(rows)
    return sorted(events, key=lambda item: instant(item[1]))


def completion(home, root, ident, turn):
    """Resolve a completed turn only inside the selected project's verified logs."""
    db = home / "state_5.sqlite"
    with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        row = conn.execute(
            "SELECT rollout_path FROM threads WHERE id = ? AND cwd IN (?, ?) "
            "AND thread_source != 'guardian_review'",
            (ident, str(root), "\\\\?\\" + str(root)),
        ).fetchone()
    if not row:
        raise ValueError("No matching project thread")
    paths = project_logs(home, root, ident, row[0])
    matches = [instant(when) for kind, when, key in thread_events(paths, None, True)
               if kind == "completed" and key == turn]
    if len(matches) != 1:
        raise ValueError(f"Expected one completion for {turn}, found {len(matches)}")
    return matches[0]


def inventory(home, root, since, excerpts, boundaries=False, through=None, starts=False):
    db = home / "state_5.sqlite"
    trouble = 0
    counts = Counter()
    with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        rows = conn.execute(
            "SELECT id, thread_source, archived, rollout_path FROM threads "
            "WHERE cwd IN (?, ?) AND updated_at >= ? AND thread_source != 'guardian_review' "
            "ORDER BY created_at, id",
            (str(root), "\\\\?\\" + str(root), int(since.timestamp())),
        ).fetchall()
    for ident, source, archived, file in rows:
        try:
            paths = project_logs(home, root, ident, file)
            events = thread_events(paths, since, boundaries, through, starts)
        except (OSError, ValueError, KeyError) as exc:
            print(ident, exc, file=sys.stderr)
            trouble += 1
            continue
        if not events:
            continue
        counts[source] += 1
        print(ident, source, f"segments={len(paths)}", "archived" if archived else "current", events[-1][1],
              dict(Counter(kind for kind, _, _ in events)))
        for kind, when, body in events:
            if kind in {"started", "completed"}:
                print(" ", when, kind, body)
            elif excerpts:
                print(" ", when, kind, " ".join(body.split())[:excerpts])
    print("Threads with activity", dict(counts), "unreadable", trouble)
    return int(trouble > 0 or not rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    start = parser.add_mutually_exclusive_group(required=True)
    start.add_argument("--since", type=instant, help="Previous task completion in ISO 8601")
    start.add_argument("--after-turn", nargs=2, metavar=("THREAD", "TURN"),
                       help="Use the unique task completion for this project thread and turn")
    parser.add_argument("--excerpts", type=int, default=0, help="Show up to N characters per request or answer")
    parser.add_argument("--boundaries", action="store_true", help="Include task completion times and turn IDs")
    parser.add_argument("--starts", action="store_true", help="Show turn IDs before completion, including delegated work")
    parser.add_argument("--through", type=instant, help="Inclusive cutoff for a reproducible review window")
    args = parser.parse_args()
    if args.after_turn:
        try:
            args.since = completion(Path.home() / ".codex", ROOT, *args.after_turn)
        except (OSError, KeyError, ValueError, sqlite3.Error) as exc:
            parser.error(str(exc))
        print("Exclusive start", args.since.isoformat())
    if args.through is not None and args.through <= args.since:
        parser.error("--through must be later than the start")
    if args.excerpts < 0:
        parser.error("Excerpt length must be nonnegative")
    sys.exit(inventory(Path.home() / ".codex", ROOT, args.since, args.excerpts, args.boundaries, args.through, args.starts))
