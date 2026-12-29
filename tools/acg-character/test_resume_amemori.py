"""Negative controls for the archived climb regression."""
import copy
import unittest
from resume_amemori import check_climb, evidence


class ClimbReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = evidence(87, 'dense155555')['results']

    def test_archive(self):
        check_climb(self.rows)

    def test_reject_corrupt_samples(self):
        for case in ('missing', 'duplicate', 'wrap', 'panel', 'station', 'rise', 'inverted', 'nan'):
            with self.subTest(case=case):
                rows = copy.deepcopy(self.rows)
                panels = rows[0]['values']
                columns = panels[0]['columns']
                edge = columns[-1]
                if case == 'missing':
                    rows.pop()
                elif case == 'duplicate':
                    rows[1] = rows[0]
                elif case == 'wrap':
                    rows[-2]['t'] = .25
                elif case == 'panel':
                    panels[1] = panels[0]
                elif case == 'station':
                    columns.pop(2)
                elif case == 'rise':
                    edge['up'] = .01
                elif case == 'inverted':
                    edge['end'][1] = edge['root'][1] + .01
                    edge['drop'] = -.01
                else:
                    edge['drop'] = float('nan')
                with self.assertRaises(ValueError):
                    check_climb(rows)

    def test_reject_wrong_player(self):
        with self.assertRaisesRegex(ValueError, 'Mixed inputs'):
            evidence(87, 'dense155555', 86)


if __name__ == '__main__':
    unittest.main()
