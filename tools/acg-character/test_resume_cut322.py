"""Negative checks for the archived Amemori 322 comparison."""
import unittest
from copy import deepcopy
from unittest.mock import patch

import resume_cut322 as audit


class RecoveryTests(unittest.TestCase):
    def test_history(self):
        rows = [[i < 4, 1, 0.2, 0.1] for i in range(8)]
        audit.check_history(rows)
        for invalid in (rows[:-1], rows[::-1], [[True, 0, 0, 1]] + rows[1:],
                        [[True, 1, float('nan'), 0]] + rows[1:]):
            with self.assertRaises(ValueError):
                audit.check_history(invalid)

    def test_keep_control_subset(self):
        pieces = {i: dict(part='red', anchor=[[0, 0, 0]], hem=[[0, -i, 0]]) for i in range(1, 7)}
        x = dict(pieces=pieces, extra=pieces)
        y = deepcopy(x)
        y['extra'][6]['hem'][0][1] = 0
        y['extra'][1]['hem'][0][1] = -2
        self.assertEqual(audit.compression(x, y, 'red'), (200, 200))

    def test_descent_can_shorten_chord(self):
        p = dict(part='red', anchor=[[0, 0, 0]], hem=[[3, -4, 0]])
        x = dict(pieces=range(5), extra=dict.fromkeys(range(5), p))
        y = deepcopy(x)
        y['extra'][0]['hem'] = [[0, -4.5, 0]]
        self.assertEqual(audit.compression(x, y, 'red'), (-500, 500))

    def test_duplicate_action(self):
        with patch.object(audit.ref, 'load', return_value={'chr_pet_s': {}}):
            with self.assertRaisesRegex(ValueError, 'Duplicate'):
                audit.load_sets(322, ['relative', 'relative'])

    def test_offline_archive(self):
        with patch.object(audit, 'urlopen', side_effect=AssertionError('Unexpected network')):
            audit.audit(['relative', 'checks'], live=False, trials=True)


if __name__ == '__main__':
    unittest.main()
