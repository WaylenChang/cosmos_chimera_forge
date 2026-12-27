"""Synthetic submission checks without a browser or character assets."""

import unittest
from audit_submissions import evaluate, LANES


class SubmissionTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(steps=i, paints=i+3, body=i+1, done810=[i, i+1, i+2],
                          time=i/30, stamp=i*33.32, debt=0, tri=10, calls=1, initial=1)
                     for i in range(727)]
        self.data = dict(raw=self.rows, hidden=False, freeze=False,
                         lanes={name: dict(errors=0) for name in LANES})

    def test_ordered(self):
        self.assertTrue(evaluate(self.data)[2])

    def test_cold_stall_despite_two_good_rates(self):
        self.rows[1]["stamp"] += 42
        self.rows[2]["stamp"] += 20
        cold, warm, ok = evaluate(self.data)
        self.assertTrue(cold["pass"] and warm["pass"])
        self.assertEqual((cold["late"], warm["late"], ok), (1, 0, False))

    def test_warm_start_debt(self):
        self.rows[96]["debt"] = .05
        cold, warm, ok = evaluate(self.data)
        self.assertTrue(cold["pass"])
        self.assertFalse(warm["pass"] or ok)

    def test_growth(self):
        self.rows[-1]["debt"] = .0011
        self.assertFalse(evaluate(self.data)[2])

    def test_excessive_catch_up(self):
        for row in self.rows:
            row["stamp"] *= .99
        self.assertFalse(evaluate(self.data)[2])

    def test_repeated_ticket(self):
        self.rows[56]["done810"][1] -= 1
        with self.assertRaises(ValueError):
            evaluate(self.data)

    def test_partial_capture(self):
        self.rows.pop()
        with self.assertRaises(ValueError):
            evaluate(self.data)

    def test_hidden(self):
        self.data["hidden"] = True
        with self.assertRaises(ValueError):
            evaluate(self.data)
