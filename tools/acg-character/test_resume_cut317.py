"""Failure cases for the read-only audit. No room, browser or capture required."""
import copy
import unittest
from contextlib import redirect_stdout
from io import StringIO

from resume_cut317 import audit, validate_clip


class FocusAudit(unittest.TestCase):
    def setUp(self):
        self.plan = [9, 'sample', [1, 2], 4]
        self.clip = dict(id='clip:9:sample', name='sample', duration=.1, advanced=4, rows=[
            dict(step=i, t=i/30, hits=[[], [], [], []], thighs=[],
                 pieces={str(k): [0]*7 for k in range(45)}, extension={'trim': 0})
            for i in (1, 2)
        ])

    def test_plan(self):
        validate_clip(self.clip, self.plan)
        for key, value in [('advanced', 3), ('id', 'clip:8:sample'), ('duration', .2),
                           ('rows', self.clip['rows'][:1]), ('rows', self.clip['rows'][::-1])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_clip(dict(self.clip, **{key: value}), self.plan)

    def test_invalid_observations(self):
        for key, value in [('step', 2), ('t', .5), ('pieces', {}), ('hits', []),
                           ('extension', {'trim': float('nan')})]:
            clip = copy.deepcopy(self.clip)
            clip['rows'][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_clip(clip, self.plan)

    def test_equal_totals_can_hide_migration(self):
        self.clip['rows'][0]['thighs'] = [['0', [['LeftUpperLeg', 2]]]]
        other = copy.deepcopy(self.clip)
        other['rows'][0]['thighs'] = [['1', [['LeftUpperLeg', 2]]]]
        output = StringIO()
        with redirect_stdout(output):
            totals, removed, added = audit({'sample': self.clip}, {'sample': other})
        self.assertEqual(totals[0], totals[1])
        self.assertEqual((removed, added), (1, 1))
        self.assertIn('Increased thigh count', output.getvalue())

    def test_mismatched_pieces(self):
        other = copy.deepcopy(self.clip)
        p = other['rows'][0]['pieces']
        p['other'] = p.pop('1')
        with self.assertRaises(ValueError):
            audit({'sample': self.clip}, {'sample': other})


if __name__ == '__main__':
    unittest.main()
