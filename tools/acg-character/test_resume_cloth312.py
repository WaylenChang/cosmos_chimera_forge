"""Offline failure cases for the read-only handoff verifier."""
import os
import tempfile
import time
import unittest
from pathlib import Path
from resume_cloth312 import check_duplicate,process,records


class HandoffTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name).resolve()

    def test_only_complete_records(self):
        path=self.folder/'clips.jsonl'
        path.write_bytes(b'[{"n":1}]\n[{"n":')
        self.assertEqual(list(records(path)),[{'n':1}])
        path.write_bytes(b'[{"n":1}]\n[{"n":\n')
        with self.assertRaises(ValueError):list(records(path))

    def test_duplicate_requires_receipt_and_full_parity(self):
        raw=self.folder/'clips.jsonl'
        secondary=self.folder/'result.json'
        raw.write_bytes(b'[{"n":1}]\n')
        secondary.write_bytes(raw.read_bytes())
        self.assertFalse(check_duplicate(self.folder))
        (self.folder/'complete.json').write_bytes(b'{}')
        self.assertEqual(check_duplicate(self.folder),secondary.stat().st_size)
        for wrong in [b'[{"n":2}]',b'[]',b'[{"n":1},{"n":2}]']:
            secondary.write_bytes(wrong)
            with self.assertRaises(ValueError):check_duplicate(self.folder)
            self.assertEqual(secondary.read_bytes(),wrong)
        secondary.write_bytes(raw.read_bytes())
        raw.write_bytes(b'[{"n":1}]')
        with self.assertRaises(ValueError):check_duplicate(self.folder)

    def test_pid_reuse_and_unrelated_process(self):
        pid=self.folder/'supervisor.pid'
        self.assertEqual(process(self.folder,'supervisor'),'missing PID')
        pid.write_text(str(os.getpid()))
        self.assertIn('different command',process(self.folder,'supervisor'))
        past=time.time()-86400
        os.utime(pid,(past,past))
        self.assertIn('reused',process(self.folder,'supervisor'))


if __name__=='__main__':unittest.main()
