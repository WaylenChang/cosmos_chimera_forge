"""Negative controls for the focused handoff. No browser or archive required."""
import copy
import unittest
from resume_cut319 import compare
from phase319 import measure
import numpy as np


class Evidence(unittest.TestCase):
    def setUp(self):
        row = dict(step=2, t=2/30, pieces={'a': [], 'b': []},
                   trace={'a':[0,1,2,1], 'b':[0,0,0,0]},
                   thighs=[['a', [['Left', 9]]]])
        self.clip = dict(id='clip', duration=1, advanced=31, rows=[row])
        self.trial = copy.deepcopy(self.clip)
        self.row = self.trial['rows'][0]

    def reject(self):
        with self.assertRaises(ValueError):
            list(compare(self.clip, self.trial))

    def test_missing_clean_trace(self):
        del self.row['trace']['b']
        self.reject()

    def test_unknown_hit(self):
        self.row['thighs'].append(['unknown', [['Right', 1]]])
        self.reject()

    def test_final_write(self):
        self.row['trace']['a'][-1] = 0
        self.reject()

    def test_phase(self):
        self.row['t'] += .001
        self.reject()

    def test_migration(self):
        self.row['thighs'][0][1][0][1] += 1
        self.assertEqual(list(compare(self.clip, self.trial))[0][2:], (1,1))

    def test_slow_middle(self):
        speed = np.array([5., .2, .4, 3.])
        self.assertEqual(measure(speed, speed+1, 2), (.2,.4,1.2,1.4,25.))
        for endpoint in (0,4):
            with self.assertRaises(ValueError):
                measure(speed, speed, endpoint)


if __name__ == '__main__':
    unittest.main()
