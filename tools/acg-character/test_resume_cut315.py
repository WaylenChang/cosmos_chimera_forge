"""Exercise signed peaks, screen scope, pairing and sparse sheet detection."""
import contextlib
import copy
import io
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from resume_cut315 import GROUPS, extensions, flags, paired, sparse_cells


def fixture():
    row = dict(t=0, pieces={'Pennant': [0, 0, 12, 0, 0, 0, 0]},
               thighs=[], hits=[[]], extension=dict.fromkeys(GROUPS, 0.0))
    return dict(id=1, name='sample', duration=0, rows=[row])


class Audit(unittest.TestCase):
    def test_extension_is_independent_of_absolute_error(self):
        clip = fixture()
        self.assertEqual(extensions(clip)['ribbon'][0], 0)
        clip['rows'][0]['extension']['ribbon'] = float('nan')
        with self.assertRaises(ValueError):
            extensions(clip)

    def test_schema_and_regression(self):
        old = fixture()
        del old['rows'][0]['extension']
        new = fixture()
        new['rows'][0]['pieces']['Pennant'][5] = 1
        self.assertFalse(any(flags(old).values()))
        self.assertTrue(flags(new)['opposed'])
        with contextlib.redirect_stdout(io.StringIO()) as log:
            paired([old], [new])
        self.assertIn('Pennant opposed', log.getvalue())

    def test_no_silent_truncation(self):
        old = fixture()
        new = copy.deepcopy(old)
        new['rows'][0]['t'] = .1
        for pair in [([old], [new]), ([old], [])]:
            with self.assertRaises(ValueError):
                paired(*pair)

    def test_missing_subject(self):
        with tempfile.TemporaryDirectory() as tmp:
            sheet = Image.new('L', (1440, 864), 255)
            sheet.paste(0, (576, 288, 864, 576))
            path = Path(tmp)/'sheet.jpg'
            sheet.save(path)
            self.assertEqual(list(sparse_cells(path)), ['side@50%'])


if __name__ == '__main__':
    unittest.main()
