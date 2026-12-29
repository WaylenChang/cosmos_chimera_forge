"""Reject incomplete, inconsistent or misclassified sleeve evidence."""
import copy
import unittest
from resume_amemori import evidence
from resume_fold90 import check_dense, check_grid


class FoldEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = evidence(90, 'dense90')['results']
        cls.grid = evidence(90, 'hit90')['results']

    def test_invalid_contact_screen(self):
        for case in ('missing', 'duplicate', 'panel', 'negative', 'subset'):
            with self.subTest(case=case):
                rows = copy.deepcopy(self.grid)
                hits = rows[0]['hits']
                key = next(k for k in hits if k.startswith('separate:'))
                if case == 'missing':
                    rows.pop()
                elif case == 'duplicate':
                    rows[1] = rows[0]
                elif case == 'panel':
                    del hits['Draped silk']
                elif case == 'negative':
                    hits[key] = -1
                else:
                    hits[key] = hits[key.split(':', 1)[1]] + 1
                with self.assertRaises(ValueError):
                    check_grid(rows)

    def test_invalid_motion_screen(self):
        for case in ('bone', 'load', 'seam', 'area', 'edge', 'length'):
            with self.subTest(case=case):
                rows = self.rows.copy()
                row = rows[0] = copy.deepcopy(rows[0])
                panel = row['values'][0]
                if case == 'bone':
                    row['bones'].pop()
                elif case == 'load':
                    row['loads'][0] = float('nan')
                elif case == 'seam':
                    panel['seam'] = .001
                elif case == 'area':
                    panel['bands'][0] *= 2
                elif case == 'edge':
                    panel['maxEdge'] = .1
                else:
                    panel['paths'][1] = 0
                with self.assertRaises(ValueError):
                    check_dense(rows)


if __name__ == '__main__':
    unittest.main()
