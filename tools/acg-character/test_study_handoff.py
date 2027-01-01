"""Offline checks. No studio, player or session database required."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from check_amemori_study import history, load_index, reviewed
from check_appearance_replay import compare_trace
from handoff_threads import instant, messages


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
