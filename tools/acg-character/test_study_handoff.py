"""Offline checks. No studio, player or session database required."""
import copy
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from check_amemori_study import history, load_index, reviewed
from check_appearance_replay import compare_trace
from handoff_threads import completion, instant, messages, project_logs, thread_events


def idle():
    parts = [["Skin", "skin", "Skin", 111371, 295244]]
    parts += [[str(i), "head" if i < 234 else "pack", "example", 3, 1] for i in range(644)]
    row = dict(i=0, t=0, parts=parts, feet=[0, 0], joints={}, top=1, vertices=sum(p[3] for p in parts),
               signature="a" * 64, indexHash="b" * 64, tested=180195, broad=4,
               hits=[["Skin", "234", 5], ["235", "Skin", 7]])
    outfit = dict.fromkeys("pack middle bottoms footwear hands hat ear".split(), "original")
    return dict(style="original", outfit=outfit, layer="dressed", name="chr_idle", k=1, n=60,
                samePack=True, mounted=["A"], remounted=["A"], rows=[row])


class StudyTests(unittest.TestCase):
    def test_siblings(self):
        rows = load_index()
        for key in ("C140", "C145", "C149"):
            self.assertEqual(history(rows, key)[:-1], history(rows, "C135"))
        self.assertEqual(history(rows, "C101")[:-1], history(rows, "C88"))
        self.assertEqual(reviewed(rows, "Bow tails"), ["C53", "C67"])
        self.assertEqual(reviewed(rows, "gloves"), ["C145"])
        self.assertEqual(reviewed(rows, "Left sleeve"), ["C93", "C101"])

    def test_missing_tick_and_wrong_outfit(self):
        base = idle()
        for change in (dict(rows=[]), dict(style="alternate"), dict(remounted=[])):
            with self.assertRaises(ValueError):
                compare_trace(base, base | change, "original", "idle", False)

    def test_pair_regression_despite_lower_total(self):
        a, b = idle(), idle()
        b["rows"][0]["hits"] = [["234", "Skin", 6], ["235", "Skin", 1]]
        with self.assertRaisesRegex(ValueError, "5 -> 6"):
            compare_trace(a, b, "original", "idle", False)

    def test_missing_screen_and_changed_surface(self):
        a = idle()
        for change in (dict(tested=0), dict(indexHash="c"*64), dict(signature=""), dict(i=1),
                       dict(hits=[["234", "Skin", 5], ["Skin", "234", 5]])):
            b = copy.deepcopy(a)
            b["rows"][0].update(change)
            with self.assertRaises(ValueError):
                compare_trace(a, b, "original", "idle", False)

    def test_order_and_limited_coverage(self):
        a, b = idle(), idle()
        b["rows"][0]["hits"] = [["Skin", "235", 7], ["234", "Skin", 5]]
        total = compare_trace(a, b, "original", "idle", False)
        self.assertEqual(total["dressed_samples_in_reduced_traces"], 1)

    def test_exact_completion(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            log = home / "archived_sessions" / "sample.jsonl"
            log.parent.mkdir()
            with sqlite3.connect(home / "state_5.sqlite") as conn:
                conn.execute("CREATE TABLE threads(id, cwd, rollout_path, thread_source)")
                conn.execute("INSERT INTO threads VALUES(?,?,?,?)", ("id", str(home), str(log), "user"))
            conn.close()
            header = dict(type="session_meta", payload=dict(id="id"))
            event = dict(type="event_msg", timestamp="2026-12-31T14:56:11.956Z",
                         payload=dict(type="task_complete", turn_id="review"))
            log.write_text(json.dumps(header) + "\n" + json.dumps(event), encoding="utf-8")
            self.assertEqual(completion(home, home, "id", "review"), instant(event["timestamp"]))
            for project, turn in [(home, "unfinished"), (home.parent, "review")]:
                with self.assertRaises(ValueError):
                    completion(home, project, "id", turn)
            with log.open("a", encoding="utf-8") as fp:
                fp.write("\n" + json.dumps(event))
            with self.assertRaisesRegex(ValueError, "found 2"):
                completion(home, home, "id", "review")

    def test_paginated_project_history(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder).resolve()
            first = home / "archived_sessions/rollout-01-thread.jsonl"
            last = home / "sessions/rollout-02-thread_next.jsonl"
            first.parent.mkdir()
            last.parent.mkdir()
            with sqlite3.connect(home / "state_5.sqlite") as conn:
                conn.execute("CREATE TABLE threads(id, cwd, rollout_path, thread_source)")
                conn.execute("INSERT INTO threads VALUES(?,?,?,?)",
                             ("thread", str(home), str(last), "agent_created_thread"))
            conn.close()

            def segment(path, records, **extra):
                header = dict(type="session_meta", payload={"id": "thread", "cwd": str(home), **extra})
                path.write_text("\n".join(map(json.dumps, [header, *records])), encoding="utf8")

            done = dict(type="event_msg", timestamp="2027-01-01T11:00:00Z",
                        payload=dict(type="task_complete", turn_id="previous"))
            request = dict(type="response_item", timestamp="2027-01-01T11:01:00Z",
                           payload=dict(type="message", role="user", content=[dict(text="Correction")]))
            segment(first, [done, request])
            segment(last, [request], history_base=dict(thread_id="thread"))
            start = completion(home, home, "thread", "previous")
            paths = project_logs(home, home, "thread", str(last))
            self.assertEqual(paths, [first, last])
            self.assertEqual(thread_events(paths, start), [("request", request["timestamp"], "Correction")])
            segment(first, [done], cwd=str(home.parent))
            with self.assertRaisesRegex(ValueError, "project mismatch"):
                completion(home, home, "thread", "previous")
            segment(first, [done], id="different")
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                completion(home, home, "thread", "previous")
            segment(last, [], history_base=dict(thread_id="other"))
            self.assertEqual(project_logs(home, home, "thread", str(last)), [last])

    def test_pending_turn_is_never_a_completion(self):
        when = "2027-01-02T05:55:58.740Z"
        start = dict(type="event_msg", timestamp=when,
                     payload={"type": "task_started", "turn_id": "pending"})
        with tempfile.TemporaryDirectory() as temp:
            paths = [Path(temp) / name for name in ("first.jsonl", "next.jsonl")]
            for path in paths:
                path.write_text(json.dumps(start), encoding="utf8")
            self.assertEqual(thread_events(paths, None, True), [])
            self.assertEqual(thread_events(paths, None, True, instant(when), starts=True),
                             [("started", when, "pending")])
            self.assertEqual(thread_events(paths, instant(when), starts=True), [])

    def test_boundaries(self):
        def ts(i):
            return f"2026-12-30T02:00:0{i}.000Z"

        events = [dict(type="event_msg", timestamp=ts(i),
                       payload={"type": "task_complete", "turn_id": str(i)}) for i in range(4)]
        events.append(dict(type="response_item", timestamp=ts(2), payload={
            "type": "message", "role": "user", "content": [
                {"text": '<codex_internal_context source="user_goal">\nUser cleared the goal.\n</codex_internal_context>'}
            ]}))
        with tempfile.TemporaryDirectory() as temp:
            logfile = Path(temp) / "events.jsonl"
            logfile.write_text("\n".join(map(json.dumps, events)), encoding="utf8")
            start, end = instant(ts(1)), instant(ts(2))
            self.assertEqual(list(messages(logfile, start, True, end)), [("completed", ts(2), "2")])
            self.assertFalse(list(messages(logfile, start, False, end)))


if __name__ == "__main__":
    unittest.main()
