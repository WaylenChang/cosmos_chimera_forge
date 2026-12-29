"""Regression tests for 703, run with python -B tools/acg-character/motion703_test.py."""
from unittest import TestCase, main
from jsonschema import ValidationError
from motion703_proposal import OUT, read, validate


class TestProposal(TestCase):
    def setUp(self):
        self.bundle=read(OUT/"proposal.json")
        self.groups=read(OUT/"character-anims.proposal.json")
        self.rows={r["action_id"]:r for r in self.bundle["clips"]}

    def test_readback(self):
        validate(self.bundle,self.groups)
        self.assertEqual(self.rows["gather_chop"]["samples"],129)
        self.assertEqual(self.rows["gather_chop"]["frames"],32)

    def test_alias_is_not_a_branch(self):
        self.rows["turn_left_90"]["modes"]=["two_handed"]
        with self.assertRaisesRegex(ValueError,"variant"):
            validate(self.bundle,self.groups)

    def test_schema(self):
        self.groups[0]["clips"][0]["alias"]="idle"
        with self.assertRaises(ValidationError):
            validate(self.bundle,self.groups)

    def test_event_clock(self):
        self.rows["gather_chop"]["events"][0]["frame"]=92
        with self.assertRaisesRegex(ValueError,"time gather_chop"):
            validate(self.bundle,self.groups)

    def test_pair(self):
        self.rows["coop_pass_drink_a"]["scene"]["transfer_frame"]=119
        with self.assertRaisesRegex(ValueError,"ownership"):
            validate(self.bundle,self.groups)

    def test_double_turn(self):
        self.rows["turn90_l"]["controller"]["add_controller_yaw"]=True
        with self.assertRaisesRegex(ValueError,"turn turn90_l"):
            validate(self.bundle,self.groups)


if __name__=="__main__":
    main()
