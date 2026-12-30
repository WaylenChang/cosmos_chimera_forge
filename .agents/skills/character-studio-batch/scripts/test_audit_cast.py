"""Offline counterexamples for the stopped cast receipt audit."""
import unittest

from audit_cast import index_assets, reset_index, stop_state, unique


class AuditCast(unittest.TestCase):
    def setUp(self):
        self.roles = {"a": {"status": "done"}, "b": {"status": "waiting"}}
        self.end = dict(status="paused", done=1, closed=False, at="t")
        self.board = dict(capacity=0, closed=False, pausedByRequest=True, stoppedAt="t",
                          rows=[dict(id=k, **v) for k, v in self.roles.items()])

    def test_explicit_stop_does_not_require_a_reset(self):
        self.assertEqual(stop_state(self.roles, False, self.end, True, self.board), ({"a"}, {"b"}))
        for board in (dict(self.board, capacity=1), dict(self.board, stoppedAt="stale"),
                      dict(self.board, rows=self.board["rows"] * 2)):
            with self.assertRaises(ValueError):
                stop_state(self.roles, False, self.end, True, board)
        with self.assertRaises(ValueError):
            stop_state(self.roles, False, self.end, False, self.board)

    def test_reset_and_active_work(self):
        end = dict(self.end, closed=True, status="reset")
        board = dict(self.board, closed=True, pausedByRequest=False)
        stop_state(self.roles, True, end, False, board)
        self.roles["b"]["status"] = "review"
        with self.assertRaises(ValueError):
            stop_state(self.roles, True, end, False, board)

    def test_clock_jitter_and_real_reset(self):
        first = dict(at=10, end=100, used=75)
        later = dict(first, at=11, end=101)
        self.assertIsNone(reset_index([first, later, dict(first, at=12, used=76)]))
        for third in (dict(later, end=102), dict(later, used=74), dict(later, at=100)):
            self.assertEqual(reset_index([first, later, third]), 2)
        with self.assertRaises(ValueError):
            reset_index([later, first])

    def test_reject_unbound_evidence(self):
        a = dict(name="a", role="r", id="one", parent="p", sha256="a"*64, bytes=3)
        b = dict(a, name="b", id="two")
        index_assets("r", [a, b], {"a", "b"})
        for other in (a, dict(b, role="s"), dict(b, parent="q"), dict(b, id="local-1"),
                      dict(b, sha256=""), dict(b, ok=False)):
            with self.assertRaises(ValueError):
                index_assets("r", [a, other], {"a", "b"})
        with self.assertRaises(ValueError):
            unique([("a", 1), ("a", 2)])


if __name__ == "__main__":
    unittest.main()
