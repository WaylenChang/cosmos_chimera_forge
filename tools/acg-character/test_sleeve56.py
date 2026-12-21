"""Negative tests for the 56g review contract. Never change archived files."""
import copy
import json
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

import tailor56

from tailor56 import validate_capture


def fixture():
    rows = []
    for clip, count, stride, rate in [('run',22,4,30),('idle',16,3,8),('walk',32,6,30)]:
        for mount, style in enumerate(['original','alternate','original']):
            for i in [0,.5,stride,2*stride,3*stride,4*stride,5*stride,count-.5]:
                faces = [dict(side=side, turn=[10.]*14, height=[1.]*51, band=[0.]*4,
                              bandY=[1.]*4, bandZ=[0.]*4, width=.4, hem=.45, rim=.36)
                         for side in ['Right','Right','Left','Left']]
                rows.append(dict(clip=clip, style=style, i=i, time=i/rate, angle=.001,
                                 data=faces, hits=None if mount==2 else [{},{},{}]))
    return rows


class SleeveCaptureTests(unittest.TestCase):
    def test_fresh_capture_never_writes_into_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / 'archive'
            root.mkdir()
            (root / 'review.cjs').write_text('frozen', encoding='utf8')
            with patch.object(tailor56, 'BASE', Path(folder)), patch.object(tailor56, 'ROOT', root), \
                    patch('verify_sleeve56.verify'), patch.object(tailor56, 'routes', return_value={}), \
                    patch('subprocess.run') as run:
                frames={'idle':[0,.5,15.5], 'walk':[0,.5,12,18,31.5], 'run':[0,.5,4,12,16,21.5]}
                sample=[r for r in fixture() if r['style']=='original' and r['hits'] is not None
                        and r['i'] in frames[r['clip']]]
                def capture(cmd, **kwargs):
                    cmd[3].write_text(json.dumps(sample),encoding='utf8')
                run.side_effect=capture
                tailor56.inspect(quick=True)
                tailor56.inspect(quick=True)
            paths = [c.args[0][1] for c in run.call_args_list]
            self.assertEqual(len(set(paths)), 2)
            self.assertTrue(all(p.parent != root and p.exists() for p in paths))
            self.assertEqual((root / 'review.cjs').read_text(), 'frozen')
            self.assertEqual(len(list(root.iterdir())), 1)

    def test_complete(self):
        validate_capture(fixture())

    def test_missing_and_duplicate(self):
        rows = fixture()
        with self.assertRaises(ValueError):
            validate_capture(rows[:-1])
        rows[1] = copy.deepcopy(rows[0])
        with self.assertRaises(ValueError):
            validate_capture(rows)

    def test_clock_style_and_remount(self):
        for index, key, value in [(24+1,'time',.5/30), (8,'style','original'),
                                  (16,'hits',[{},{},{}]), (0,'angle',-.001)]:
            with self.subTest(index=index):
                rows = fixture()
                rows[index][key] = value
                with self.assertRaises(ValueError):
                    validate_capture(rows)

    def test_scope_omissions_and_regressions(self):
        for hits in [None, [], [{},{}], [{'skin':1},{},{}], [{},{'glove':1},{}], [{},{},{'trim':1}]]:
            with self.subTest(hits=hits):
                rows = fixture()
                rows[55]['hits'] = hits
                with self.assertRaises(ValueError):
                    validate_capture(rows)

    def test_face_errors(self):
        for key, value in [('rim',0),('width',float('inf')),('turn',[float('nan')]*14),
                           ('height',[1.]*50),('side','Right')]:
            with self.subTest(key=key):
                rows = fixture()
                rows[7]['data'][2][key] = value
                with self.assertRaises(ValueError):
                    validate_capture(rows)


if __name__ == '__main__':
    unittest.main()
