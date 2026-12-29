import tempfile
import unittest
from pathlib import Path

from audit_studio import child, reconcile


class TestReconcile(unittest.TestCase):
    def setUp(self):
        self.role = "chr_example"
        self.row = dict(role=self.role, status="checked", receipt="a.json")
        self.lane = dict(mode="stopped", rows=[self.row])

    def test_same_receipt_and_waiting_placeholder(self):
        waiting = dict(mode="stopped", rows=[dict(role=self.role, status="waiting")])
        self.assertEqual(reconcile([self.role], [waiting, self.lane, self.lane]),
                         {self.role: "a.json"})

    def test_conflicting_receipts(self):
        other = dict(mode="stopped", rows=[dict(self.row, receipt="b.json")])
        with self.assertRaises(ValueError):
            reconcile([self.role], [self.lane, other])

    def test_active_and_interrupted_lanes(self):
        for lane in [dict(self.lane, child=[123, 456]), dict(self.lane, mode="running"),
                     dict(mode="stopped", rows=[dict(self.row, status="active")])]:
            with self.assertRaises(ValueError):
                reconcile([self.role], [lane])

    def test_missing_role(self):
        with self.assertRaises(ValueError):
            reconcile([self.role, "chr_other"], [self.lane])

    def test_path_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                child(Path(tmp), "..")
