"""Regression tests for false real-time claims. No browser or study files needed."""
import unittest
from unittest.mock import patch
import sweep106
from resume_live105 import compare
from sustain105 import score


def trial():
    return [dict(now=i*1000/30,paints=i,steps=i,t=i/30,initial=1,debt=0,
                 parallel=i,matrixBatches=i,tension=2*i,fields=i,body=i)
            for i in range(601)]


class LiveGate(unittest.TestCase):
    def test_rate_and_summary(self):
        result=score(105,trial())
        self.assertTrue(result['passed'])
        with self.assertRaises(ValueError):
            compare(result,dict(result,speed=.3))

    def test_slow_and_debt(self):
        marks=trial()
        marks[-1]['debt']=.02
        self.assertFalse(score(105,marks)['passed'])
        marks[-1].update(debt=0,now=21000)
        self.assertFalse(score(105,marks)['passed'])

    def test_duplicate_then_catch_up(self):
        marks=trial()
        marks[10].update(steps=9,t=9/30)
        self.assertFalse(score(105,marks)['passed'])

    def test_worker_entry_uses_same_gate(self):
        marks=trial()
        with patch.object(sweep106,'run') as launch, patch.object(sweep106,'report',return_value='mounted'), \
             patch.object(sweep106,'read',return_value={'marks':marks}):
            self.assertEqual(sweep106.metrics(106,'example','mounted'),score(106,marks))
            launch.assert_called_once_with(106,'example')

    def test_archived_gate_cannot_be_promoted(self):
        marks=trial()
        marks[14].update(t=13/30,steps=13)
        actual=score(106,marks)
        with self.assertRaises(ValueError):
            compare(actual,dict(actual,passed=True))

    def test_invalid_evidence(self):
        for i,key,value in ((5,'initial',2),(5,'t',1),(5,'paints',4),
                            (5,'now',float('nan')),(-1,'matrixBatches',0),(-1,'now',19999)):
            with self.subTest(key=key):
                marks=trial()
                marks[i][key]=value
                with self.assertRaises(ValueError):
                    score(105,marks)


if __name__=='__main__':
    unittest.main()
