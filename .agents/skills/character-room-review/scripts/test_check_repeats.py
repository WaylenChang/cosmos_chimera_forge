import json
import unittest

from check_repeats import check, check_menu


class TestRepeatAudit(unittest.TestCase):
    def setUp(self):
        names = [str(i) for i in range(1561)]
        self.catalog = dict(missing=[], actions=names[:1443], combo=names[:1443], plans={})
        self.seams = dict(errors=[], data=[])
        for i, name in enumerate(names):
            tail = int(i < 1107)
            self.catalog["plans"][name] = dict(ticks=30, tail=tail, period=(30 + tail) / 30)
            row = dict(name=name, tail=tail, entryStep=0, exitStep=0, maxBody=0,
                       maxProp=0, propAngle=0, endGap=0, repeat=0)
            if i < 1502:
                row["toolGap"] = 0
            self.seams["data"].append(row)

    def test_extra_catch_is_outside_attack_menu(self):
        menu = {f"chr_atk_{i}": {} for i in range(686)}
        menu.update({str(i): {} for i in range(815)})
        player = "const combat794=" + json.dumps(menu) + ";"
        plans = dict(menu, chr_atk_boomerang_catch={})
        self.assertEqual(check_menu(plans, player)["attacks"], 686)
        del plans["chr_atk_0"]
        with self.assertRaises(ValueError):
            check_menu(plans, player)

    def test_complete(self):
        self.assertEqual(check(self.catalog, self.seams)["returns"], 1107)

    def test_truncated_pair(self):
        self.catalog["plans"].pop(self.seams["data"].pop()["name"])
        with self.assertRaises(ValueError):
            check(self.catalog, self.seams)

    def test_picker_mismatch(self):
        self.catalog["combo"].pop()
        with self.assertRaises(ValueError):
            check(self.catalog, self.seams)

    def test_clock_mismatch(self):
        self.catalog["plans"]["0"]["period"] = 1
        with self.assertRaises(ValueError):
            check(self.catalog, self.seams)

    def test_duplicate_seam(self):
        self.seams["data"].append(self.seams["data"][0])
        with self.assertRaises(ValueError):
            check(self.catalog, self.seams)

    def test_bad_boundary(self):
        row = self.seams["data"][0]
        for key, value in [("entryStep", float("nan")), ("repeat", 1), ("toolGap", 0.1)]:
            row[key] = value
            with self.assertRaises(ValueError):
                check(self.catalog, self.seams)
            row[key] = 0
