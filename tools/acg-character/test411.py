"""Offline gates for the private GPU trial. Synthetic marks are never benchmark evidence."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import perf411
from stage411 import ROOM, release, source


class TestGPUStudy(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(now=1000*i/30,t=i/30,debt=0.0,paints=i,steps=96+i,
                          parallel=i,body=i,
                          gpu=dict(ticks=i,arms=2*i,legs=i,links=1,faces=84482,mode=411))
                     for i in range(601)]

    def score(self, rows):
        with patch.object(perf411,'report'):
            return perf411.assess(ROOM/'synthetic',dict(marks=rows),411)

    def test_live_rate(self):
        self.assertTrue(self.score(self.rows)['passed'])
        slow=deepcopy(self.rows)
        for row in slow:
            row['now']*=2
        self.assertFalse(self.score(slow)['passed'])
        self.rows[-1]['debt']=.04
        self.assertFalse(self.score(self.rows)['passed'])

    def test_dropped_work(self):
        for key in ('legs','arms','ticks','faces','mode','links'):
            m=deepcopy(self.rows)
            m[280]['gpu'][key]=0
            with self.subTest(key=key), self.assertRaises((RuntimeError,AssertionError,ValueError)):
                self.score(m)

    def test_missing_dependency(self):
        for field in ('parallel','body'):
            m=deepcopy(self.rows)
            m[120][field]-=1
            with self.assertRaises((RuntimeError,AssertionError,ValueError)):
                self.score(m)

    def test_derivative_is_private(self):
        self.assertNotEqual(ROOM,release.DEST)
        self.assertEqual(source(),(ROOM/'studio.js').read_bytes())
        self.assertEqual(release.digest(ROOM/'amemori_sumiha.glb'),
                         release.MANIFEST['inputs']['amemori_sumiha.glb'])
        self.assertEqual(release.digest(release.DEST/'studio.js'),
                         release.MANIFEST['generated']['studio.js'])


if __name__=='__main__':
    unittest.main()
