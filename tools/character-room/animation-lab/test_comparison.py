"""Small deterministic checks for the comparison metrics, without video inference."""
import unittest

from compare_methods import consensus, jump_scores, landmarks


def skeleton(*observations):
    points = [[0, 0, 0] for _ in range(15)]
    for index, x, y in observations:
        points[index] = [x / 400, y / 225, 1]
    return points


class PoseScores(unittest.TestCase):
    def test_one_wrist_cannot_satisfy_two_targets(self):
        frames = [[0, skeleton((5, 50, 95))]]
        refs = {0: ([], [(54, 95), (45, 95)], [])}
        self.assertEqual(landmarks(frames, refs), [1, 2])
        frames[0][1] = skeleton((6, 45, 95), (5, 54, 95))
        self.assertEqual(landmarks(frames, refs), [2, 2])
        frames[0][1] = skeleton()
        self.assertEqual(landmarks(frames, refs), [0, 2])

    def test_isolated_jump_only_when_triplet_visible(self):
        def test(positions, dt=66):
            return jump_scores([[dt*i, skeleton((0,x,100)) if x else skeleton()]
                                for i,x in enumerate(positions)])
        self.assertEqual(test([100, 156, 105]), ({'1': [0]}, 1))
        self.assertEqual(test([100, 156, 209]), ({}, 1))
        self.assertEqual(test([100, None, 105]), ({}, 0))
        self.assertEqual(test([100, 156, 105], dt=100), ({}, 0))

    def test_consensus_requires_independent_same_side_support(self):
        views = {'A': [(0, 80, 125), (5, 100, 140)],
                 'B': [(0, 81, 126), (6, 100, 140)],
                 'C': [(0, 151, 185), (5, 50, 100)]}
        layers = {code: {'frames': [[0, skeleton(*points)]]} for code, points in views.items()}
        body = consensus(layers)['frames'][0][1]
        self.assertIn(body[0], [layers[c]['frames'][0][1][0] for c in 'AB'])
        self.assertEqual([body[j][2] for j in [5,6]], [0,0])


if __name__ == '__main__':
    unittest.main()
