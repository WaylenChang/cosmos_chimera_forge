import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

tool = Path(__file__).resolve().parents[1] / "acg-character/quality_gate.py"
spec = importlib.util.spec_from_file_location("quality_gate", tool)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class CharacterQualityGateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        asset, proof = base / "candidate", base / "render"
        asset.write_bytes(b"model")
        proof.write_bytes(b"evidence")
        self.path = base / "card.json"
        self.rubric = json.loads(gate.RUBRIC.read_text(encoding="utf8"))
        manifest = base / "inventory.json"
        manifest.write_text(json.dumps({"wardrobe": {"Coat": "cloth", "Clasp": "rigid"},
                                        "hair": {"Locks": "flexible"}, "motion": {"Roll": "roll", "chr_jump": "cycle", "chr_run": "cycle", "squat_to_stand": "cycle", "chr_idle": "cycle"}}), encoding="utf8")
        gate.create(SimpleNamespace(inventory=manifest, card=self.path, scope="full", items=["all"],
                                    assets=[asset], evidence=[proof]), self.rubric)
        self.card = json.loads(self.path.read_text(encoding="utf8"))
        self.card["reviewer"] = "reviewer"
        for item, row in self.card["review"].items():
            row["issues"] = []
            for dim in row.keys() - {"issues", "criteria"}:
                row[dim].update(score=10, note="Verified at designated view", evidence=["render"])

    def result(self):
        self.path.write_text(json.dumps(self.card), encoding="utf8")
        with contextlib.redirect_stdout(io.StringIO()):
            return gate.check(self.path, self.rubric)

    def test_all_dimensions_and_items_required(self):
        self.assertEqual(self.result(), 0)
        cell = self.card["review"]["hair/Locks"]["spatial"]
        for score in (0, 4, 7, None):
            with self.subTest(score=score):
                cell["score"] = score
                self.assertEqual(self.result(), 1)
        cell["score"] = 8
        self.assertEqual(self.result(), 0)
        cell["evidence"] = []
        self.assertEqual(self.result(), 1)

    def test_weighted_grade_and_excluded_dimensions(self):
        row = self.card["review"]["reference.alignment"]
        self.assertNotIn("fold", row)
        row["geometry"]["score"] = 8
        self.path.write_text(json.dumps(self.card), encoding="utf8")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(gate.check(self.path, self.rubric), 0)
        self.assertIn("reference.alignment　通過　加權分 8.89/10", output.getvalue())
        row["fold"] = row["geometry"].copy()
        with self.assertRaisesRegex(ValueError, "dimensions mismatch"):
            self.result()

    def test_card_cannot_override_weights(self):
        self.card["review"]["motion/Roll"]["temporal"]["weight"] = 0
        with self.assertRaisesRegex(ValueError, "weight mismatch"):
            self.result()

    def test_open_and_unreviewed_existing_issues(self):
        for issues in (["clipping"], None):
            self.card["review"]["motion/Roll"]["issues"] = issues
            self.assertEqual(self.result(), 1)

    def test_no_dropped_item_in_full_review(self):
        self.card["items"].remove("hair")
        self.assertNotIn("hair", self.card["review"])
        with self.assertRaises(ValueError):
            self.result()

    def test_replaced_evidence_or_asset_invalidates_reviews(self):
        for name in ("candidate", "render"):
            with self.subTest(name=name):
                path = self.path.parent / name
                original = path.read_bytes()
                path.write_bytes(b"replaced")
                with self.assertRaises(ValueError):
                    self.result()
                path.write_bytes(original)

    def test_invalid_scores_and_unknown_evidence(self):
        cell = self.card["review"]["hair/Locks"]["geometry"]
        for invalid in (True, 11, -1, "3"):
            cell["score"] = invalid
            with self.assertRaises(ValueError):
                self.result()
        cell.update(score=8, evidence=["unregistered"])
        with self.assertRaises(ValueError):
            self.result()


    def test_each_required_hair_dimension_blocks_independently(self):
        for dim in ("geometry", "spatial", "temporal", "color", "surface", "assembly", "readability"):
            with self.subTest(dim=dim):
                cell = self.card["review"]["hair/Locks"][dim]
                cell["score"] = 7
                self.assertEqual(self.result(), 1)
                cell["score"] = 10

    def test_isolated_wardrobe_and_body_require_separate_motion_evidence(self):
        for item in ("clothes_only", "body_only"):
            with self.subTest(item=item):
                self.assertGreater(self.rubric["items"]["body_only.tissue" if item == "body_only" else item + ".isolation"]["weights"]["physics"], 0)
                cell = self.card["review"][item + ".isolation"]["temporal"]
                proof = cell["evidence"]
                cell["evidence"] = []
                self.assertEqual(self.result(), 1)
                cell["evidence"] = proof
                self.assertEqual(self.result(), 0)

    def test_part_and_motion_grades_block_independently(self):
        for item, dimension in (("wardrobe/Coat", "fold"), ("wardrobe/Clasp", "detail"),
                                ("hair/Locks", "physics"), ("motion/Roll", "temporal")):
            cell = self.card["review"][item][dimension]
            cell["score"] = 7
            self.assertEqual(self.result(), 1)
            cell["score"] = cell["minimum"]
        self.assertNotIn("fold", self.card["review"]["wardrobe/Clasp"])
        self.assertEqual(self.result(), 0)
        del self.card["review"]["wardrobe/Coat"]
        with self.assertRaises(ValueError):
            self.result()

    def test_missing_inventory_cannot_pass_an_aggregate_review(self):
        del self.card["inventory"]
        self.card["review"] = {k: v for k, v in self.card["review"].items() if "/" not in k}
        self.assertEqual(self.result(), 1)

    def test_partial_scope_expands_and_cannot_drop_a_specialist_check(self):
        args = SimpleNamespace(card=self.path.with_name("face.json"), scope="face", items=["face"],
                               assets=[self.path.parent / "candidate"], evidence=[self.path.parent / "render"])
        gate.create(args, self.rubric)
        card = json.loads(args.card.read_text(encoding="utf8"))
        expected = {k for k, v in self.rubric["items"].items() if v.get("parent") == "face"}
        self.assertEqual(set(card["items"]), {"face", *expected})
        self.assertIn("face.morphs", expected)
        card["items"].remove("face.morphs")
        del card["review"]["face.morphs"]
        args.card.write_text(json.dumps(card), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "Missing checks"):
            gate.check(args.card, self.rubric)

    def test_specialist_low_or_missing_score_blocks_a_passing_parent(self):
        cell = self.card["review"]["face.morphs"]["temporal"]
        for value in (7, None):
            cell["score"] = value
            self.assertEqual(self.result(), 1)

    def test_optional_scope_requires_reason_and_bound_evidence(self):
        item = "rig.retarget"
        for dim in self.card["review"][item].keys() - {"issues", "criteria"}:
            self.card["review"][item][dim]["score"] = None
        self.assertEqual(self.result(), 1)
        self.card["not_applicable"][item] = {"reason": "mesh-only edit", "evidence": ["render"]}
        self.assertEqual(self.result(), 0)
        self.card["not_applicable"][item]["evidence"] = ["absent"]
        with self.assertRaisesRegex(ValueError, "registered evidence"):
            self.result()
        self.card["not_applicable"] = {"face.profile": {"reason": "skip", "evidence": ["render"]}}
        with self.assertRaisesRegex(ValueError, "only conditional"):
            self.result()

    def test_equipped_pendant_limit_counts_assemblies_and_excludes_backpack(self):
        for count in (0, 1, 2, 3):
            with self.subTest(count=count):
                wardrobe = {"Pack": {"type": "flexible", "role": "backpack", "components": ["strap"]}}
                for i in range(count):
                    wardrobe[f"Charm {i}"] = {"type": "rigid", "role": "pendant", "components": [f"cord {i}"]}
                manifest = self.path.parent / f"parts-{count}.json"
                manifest.write_text(json.dumps({"wardrobe": wardrobe}), encoding="utf8")
                path = self.path.parent / f"equipment-{count}.json"
                gate.create(SimpleNamespace(inventory=manifest, card=path, scope="equipment", items=["wardrobe"],
                                            assets=[self.path.parent/"candidate"], evidence=[self.path.parent/"render"]),
                            self.rubric)
                card = json.loads(path.read_text(encoding="utf8"))
                card["reviewer"] = "reviewer"
                for row in card["review"].values():
                    row["issues"] = []
                    for dim in row.keys() - {"issues", "criteria"}:
                        row[dim].update(score=10, note="Checked", evidence=["render"])
                path.write_text(json.dumps(card), encoding="utf8")
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(gate.check(path, self.rubric), int(count > 2))
                self.assertEqual("吊飾數量未通過" in output.getvalue(), count > 2)

    def test_fixed_garment_details_share_only_owner_shape_and_color(self):
        owners = {"Coat": {"type": "cloth", "details": ["Pocket", "Belt"]}, "Cup": "rigid"}
        rows = gate.inspection_rows(self.rubric, ["wardrobe"], {"wardrobe": owners})
        self.assertEqual(set(rows), {"wardrobe/Coat", "wardrobe/Cup"})
        coat = rows["wardrobe/Coat"]
        included = {dim for dim, target in coat["targets"].items() if "Pocket" in target}
        self.assertEqual(included, {"geometry", "color"})
        for dim in included:
            target = coat["targets"][dim]
            self.assertIn("Pocket", target)
            self.assertIn("Belt", target)
        for conflict in ({"Pocket": "cloth"}, {"Skirt": {"type": "cloth", "details": ["Belt"]}}):
            with self.assertRaises(ValueError):
                gate.inspection_rows(self.rubric, ["wardrobe"], {"wardrobe": owners | conflict})

    def test_historical_source_chapters_require_exact_archive(self):
        for name in ("quality-rubric-v8-original.json", "quality-rubric-v8-pre-routing.json"):
            with self.subTest(archive=name):
                old = gate.RUBRIC.with_name(name)
                self.card["rubric_sha256"] = gate.digest(old)
                inventory = json.loads((self.path.parent / self.card["inventory"]).read_bytes())
                rows = gate.inspection_rows(json.loads(old.read_bytes()), self.card["items"], inventory)
                for key, row in self.card["review"].items():
                    row["criteria"] = gate.review_criteria(rows[key])
                self.assertEqual(self.result(), 0)
        self.card["rubric_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Rubric changed"):
            self.result()

    def test_section_sources_resolve_and_cover_subject_chapters(self):
        base = gate.RUBRIC.parents[1]
        chapters = {}
        for path in [base / "SKILL.md", *(base / "references").glob("*.md")]:
            sections = set()
            fence = None
            for line in path.read_text(encoding="utf8").splitlines():
                if line.startswith(("```", "~~~")):
                    fence = None if fence else line[:3]
                elif not fence and line.startswith(("# ", "## ", "### ")):
                    sections.add(line.split(" ", 1)[1])
            chapters[path.relative_to(base).as_posix()] = sections
        covered = set()
        for key, spec in self.rubric["items"].items():
            if "parent" not in spec:
                continue
            self.assertIn(spec["parent"], self.rubric["items"], key)
            for source in spec["sources"]:
                path, heading = source.split("#", 1)
                self.assertIn(heading, chapters[path], key)
                covered.add(source)
        for spec in [*self.rubric["inventory_templates"].values(), *self.rubric["clip_profiles"].values()]:
            for source in spec["sources"]:
                path, heading = source.split("#", 1)
                self.assertIn(heading, chapters[path])
                covered.add(source)
        # New guidance can extend the chapter index without invalidating v8 card hashes.
        additions = json.loads((base / "references/review-sources.json").read_bytes())
        for key, sources in additions.items():
            self.assertIn("parent", self.rubric["items"][key], key)
            self.assertTrue(sources, key)
            for source in sources:
                path, heading = source.split("#", 1)
                self.assertIn(heading, chapters[path], key)
                covered.add(source)
        for path, headings in chapters.items():
            if path.endswith("quality-gate.md"):
                continue  # Defines scoring mechanics shared by every row.
            text = (base / path).read_text(encoding="utf8")
            for heading in headings:
                if ("## " + heading) in text or len(headings) == 1:
                    self.assertIn(path + "#" + heading, covered)

    def report(self):
        self.path.write_text(json.dumps(self.card), encoding="utf8")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            status = gate.check(self.path, self.rubric)
        return status, output.getvalue()

    def test_parent_grade_and_acceptance_are_independent(self):
        # Alignment and brief have different shares; other reference checks stay at ten.
        row = self.card["review"]["reference.alignment"]
        row["geometry"].update(score=6, finding="landmark-offset")
        expected_leaf = (6 * 5 + 10 * 4) / 9
        specs = self.rubric["items"]
        total = sum(spec["share"] for spec in specs.values() if spec.get("parent") == "reference")
        expected = 10 - (10 - expected_leaf) * specs["reference.alignment"]["share"] / total
        status, report = self.report()
        self.assertEqual(status, 1)
        self.assertIn(f"參考與對位　待修　加權分 {expected:.2f}/10", report)
        row["geometry"].update(score=None, finding="")
        self.assertIn("參考與對位　待補證　加權分 待補證", self.report()[1])

    def test_parent_cannot_be_excluded(self):
        self.card["not_applicable"]["wardrobe"] = {"reason": "skip", "evidence": ["render"]}
        with self.assertRaisesRegex(ValueError, "Invalid exclusions"):
            self.result()

    def test_one_owner_and_cross_state_blocker(self):
        roll = self.card["review"]["motion/Roll"]["temporal"]
        roll.update(score=5, finding="roll-seam")
        self.card["blocked_by"]["clothes_only.isolation"] = ["motion/Roll"]
        status, report = self.report()
        self.assertEqual(status, 1)
        self.assertIn("純服裝（人體透明）　受阻於 motion/Roll　加權分 10.00/10", report)
        self.card["review"]["body_only.isolation"]["temporal"].update(score=6, finding="roll-seam")
        with self.assertRaisesRegex(ValueError, "duplicate finding"):
            self.result()

    def test_same_kind_mesh_count_does_not_change_group_share(self):
        self.card["review"]["wardrobe/Clasp"]["detail"]["score"] = 8
        before = self.report()[1]
        manifest = self.path.parent / "inventory.json"
        data = json.loads(manifest.read_text())
        data["wardrobe"]["Clasp2"] = "rigid"
        manifest.write_text(json.dumps(data))
        self.card["evidence"]["inventory.json"] = gate.digest(manifest)
        self.card["review"]["wardrobe/Clasp2"] = self.card["review"]["wardrobe/Clasp"].copy()
        after = self.report()[1]
        label = self.rubric["items"]["wardrobe"]["name"] + "　"
        self.assertEqual(next(x for x in before.splitlines() if x.startswith(label)),
                         next(x for x in after.splitlines() if x.startswith(label)))

    def test_extra_actions_do_not_score_and_missing_basic_action_blocks(self):
        manifest = self.path.parent / "inventory.json"
        data = json.loads(manifest.read_text())
        data["motion"]["chr_knockdown"] = "cycle"
        del data["motion"]["squat_to_stand"]
        manifest.write_text(json.dumps(data))
        self.card["evidence"]["inventory.json"] = gate.digest(manifest)
        del self.card["review"]["motion/squat_to_stand"]
        status, report = self.report()
        self.assertEqual(status, 1)
        self.assertIn("待補基本動作 support", report)
        self.assertNotIn("motion/chr_knockdown", report)

    def test_custom_clip_expands_profile_once(self):
        rows = gate.inspection_rows(self.rubric, ["motion"], {"motion": {"Dive": "roll"}})
        self.assertEqual(list(rows), ["motion/Dive"])
        self.assertIn(self.rubric["clip_profiles"]["roll"]["criteria"][0], rows["motion/Dive"]["criteria"])
        self.assertNotIn("motion.roll", self.card["review"])

    def test_v4_card_requires_new_grades(self):
        self.card["version"] = 4
        with self.assertRaisesRegex(ValueError, "version"):
            self.result()

    def test_legacy_card_requires_reassessment(self):
        del self.card["version"]
        with self.assertRaisesRegex(ValueError, "version"):
            self.result()

    def test_separate_floor_and_weighted_average(self):
        cell = self.card["review"]["wardrobe/Clasp"]["readability"]
        self.assertEqual(cell["minimum"], 7)
        cell["score"] = 7
        self.assertEqual(self.result(), 0)
        cell["minimum"] = 6
        with self.assertRaisesRegex(ValueError, "minimum mismatch"):
            self.result()
        cell["minimum"] = 7
        row = self.card["review"]["delivery.lod_cost"]
        for dim in row.keys() - {"issues", "criteria"}:
            row[dim]["score"] = row[dim]["minimum"]
        self.assertEqual(self.result(), 1)

    def test_group_coverage_and_member_failure(self):
        self.result()
        groups = self.path.with_name("groups.json")
        groups.write_text(json.dumps({"kit": ["wardrobe/Coat","wardrobe/Clasp"], "locks": ["hair/Locks"]}))
        target = self.path.with_name("grouped.json")
        gate.regroup(SimpleNamespace(card=target, source=self.path, groups=groups), self.rubric)
        self.path = target
        self.card = json.loads(target.read_text(encoding="utf8"))
        self.assertEqual(self.result(), 1)
        for label,members in json.loads(groups.read_text()).items():
            self.card["group_review"][label]["checked_members"] = members
        row = self.card["review"]["wardrobe/Clasp"]
        cell = row.pop("detail")
        self.card["group_review"]["kit"]["dimensions"]["detail"].update(score=9,note="Checked all fasteners",evidence=["render"])
        self.assertEqual(self.result(), 0)
        kit = self.card["group_review"]["kit"]
        shared = kit["dimensions"]["detail"]
        shared["covered_members"] = ["wardrobe/Coat"]
        self.assertEqual(self.result(), 1)
        shared["covered_members"] = ["wardrobe/Clasp"]
        self.assertEqual(self.result(), 0)
        kit["exceptions"] = {"wardrobe/Clasp": {"detail": "hidden fastener"}}
        self.assertEqual(self.result(), 1)
        shared["covered_members"] = ["hair/Locks"]
        with self.assertRaisesRegex(ValueError, "invalid member coverage"):
            self.result()
        del shared["covered_members"]
        del kit["exceptions"]
        row["detail"] = {**cell, "score": 8, "finding": "clasp outline"}
        self.assertEqual(self.result(), 1)
        row["detail"] = cell
        row["issues"] = ["Cannot swap the clasp"]
        self.assertEqual(self.result(), 1)

    def test_fixed_eight_legacy_card(self):
        self.card.pop("policy_sha256")
        for row in self.card["review"].values():
            for dim in row.keys() - {"issues", "criteria"}:
                row[dim].pop("minimum")
        self.card["review"]["wardrobe/Clasp"]["detail"]["score"] = 8
        self.assertEqual(self.result(), 0)

    def test_grouped_init_is_sparse_and_preserves_material_applicability(self):
        groups = self.path.with_name("groups.json")
        args = SimpleNamespace(card=self.path.with_name("kit.json"), groups=groups, scope="wardrobe",
                               items=["wardrobe"], assets=[self.path.parent / "candidate"],
                               evidence=[self.path.parent / "render"], inventory=self.path.with_name("kit-inventory.json"))
        args.inventory.write_text(json.dumps({"wardrobe": {"Coat": "cloth", "Clasp": "rigid"}}))
        groups.write_text(json.dumps({"kit": ["wardrobe/Coat", "wardrobe/Clasp"]}))
        gate.create(args, self.rubric)
        card = json.loads(args.card.read_text(encoding="utf8"))
        self.assertEqual(set(card["review"]["wardrobe/Clasp"]), {"issues", "criteria"})
        cells = card["group_review"]["kit"]["dimensions"]
        self.assertIn("fold", cells)
        rows = gate.inspection_rows(self.rubric, card["items"], json.loads(args.inventory.read_text()))
        gate.apply_groups(card, self.path.parent, rows, self.rubric, json.loads(gate.POLICY.read_text()))
        self.assertNotIn("fold", card["review"]["wardrobe/Clasp"])
        self.assertEqual(card["review"]["wardrobe/Coat"]["fold"]["minimum"], 9)
        groups.write_text(json.dumps({"kit": ["wardrobe/Coat"]}))
        with self.assertRaisesRegex(ValueError, "cover every"):
            gate.create(args, self.rubric)
        groups.write_text(json.dumps({"kit": ["wardrobe/Coat","wardrobe/Clasp"], "clip": ["wardrobe/Clasp"]}))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            gate.create(args, self.rubric)

    def workflow(self, *args):
        return subprocess.run([sys.executable, "-X", "utf8", str(tool), *map(str, args)],
                              capture_output=True, encoding="utf8")

    def test_direct_pair_matrix_and_worst_member(self):
        base = self.path.parent
        record = dict(item="wardrobe/Coat", baseline="v1", candidate="v2", target="fit",
                      worst_member="clasp", worst_condition="roll",
                      contacts=[{"slots": ["coat", "clasp"], "styles": {"coat": ["a", "b"], "clasp": ["x", "y"]}}])
        cases = [["overall"], ["worst"]] + [["coat", a, "clasp", b, pose] for a in "ab"
                                             for b in "xy" for pose in ("static", "worst_pose")]
        record["observations"] = [dict(case=case, result="pass", note="same camera", evidence=["render"]) for case in cases]
        def outcome():
            self.path.write_text(json.dumps(record))
            return self.workflow("preflight", self.path).returncode
        self.assertEqual(outcome(), 0)
        record["observations"][-1]["result"] = "fail"
        self.assertEqual(outcome(), 1)
        record["observations"].pop()
        self.assertEqual(outcome(), 1)
        (base / "render").unlink()
        self.assertEqual(outcome(), 2)

    def test_card_bound_closeout_profiles(self):
        report = self.path.with_name("preflight.json")
        for profile, phases in (("squat_fit", ["standing", "bottom", "rising"]),
                                ("idle_cloth", ["stable", "outer_clearance", "no_jitter"]),
                                ("attachment", ["prior_problem", "mount"])):
            self.card["closeout_profiles"] = {"wardrobe/Coat": profile}
            self.result()
            record = dict(item="wardrobe/Coat", baseline="v1", candidate="v2", target="fit",
                          worst_member="coat", worst_condition="pose", contacts=[], observations=[])
            def outcome():
                report.write_text(json.dumps(record))
                return self.workflow("preflight", report, "--card", self.path).returncode
            for phase in phases:
                self.assertEqual(outcome(), 1)
                record["observations"].append(dict(case=[phase], result="pass", note="visible", evidence=["render"]))
            self.assertEqual(outcome(), 0)
            record["observations"][0]["result"] = "fail"
            self.assertEqual(outcome(), 1)
            record["profile"] = "other"
            self.assertEqual(outcome(), 2)

    def test_retention_and_evidence_reuse(self):
        base = self.path.parent
        record = dict(evidence="render", evidence_sha256=self.card["evidence"]["render"])
        specs = {k: "c"*64 for k in ("component", "material", "rig", "motion", "capture")}
        for side in ("source", "candidate"):
            manifest = base / (side + "-inputs.json")
            binding = dict(assets=self.card["assets"], evidence_sha256=record["evidence_sha256"], dependencies=specs)
            manifest.write_text(json.dumps(binding))
            self.card["evidence"][manifest.name] = gate.digest(manifest)
            path = base / (side + ".json")
            path.write_text(json.dumps(self.card))
            record[side] = dict(card=path.name, manifest=manifest.name)
        self.path.write_text(json.dumps(record))
        self.assertEqual(self.workflow("reuse", self.path).returncode, 0)
        record["kind"] = "cloth_cache"
        self.path.write_text(json.dumps(record))
        self.assertEqual(self.workflow("reuse", self.path).returncode, 2)
        specs.update(colliders="a"*64, solver="b"*64)
        for side in ("source", "candidate"):
            manifest = base / record[side]["manifest"]
            manifest.write_text(json.dumps(binding))
            self.card["evidence"][manifest.name] = gate.digest(manifest)
        for side in ("source", "candidate"):
            path = base / record[side]["card"]
            path.write_text(json.dumps(self.card))
        self.assertEqual(self.workflow("reuse", self.path).returncode, 0)
        source_card = base / record["source"]["card"]
        saved_source = json.loads(source_card.read_text())
        del saved_source["evidence"][manifest.name]
        source_card.write_text(json.dumps(saved_source))
        specs["solver"] = "e"*64
        manifest.write_text(json.dumps(binding))
        self.assertEqual(self.workflow("reuse", self.path).returncode, 2)
        self.card["evidence"][manifest.name] = gate.digest(manifest)
        path.write_text(json.dumps(self.card))
        self.assertEqual(self.workflow("reuse", self.path).returncode, 1)
        self.assertEqual(self.workflow("retention", "--cards", path, "--expire", base / "render").returncode, 1)
        self.assertEqual(self.workflow("retention", "--cards", path, "--expire", base / "expired").returncode, 0)
        self.assertTrue((base / "render").is_file())

    def test_progress_compares_actual_threshold_crossings(self):
        old = self.path.with_name("previous.json")
        cell = self.card["review"]["hair/Locks"]["spatial"]
        cell.update(score=7, finding="shape", note="inspected")
        old.write_text(json.dumps(self.card))
        cell.update(score=8, finding="")
        self.result()
        result = self.workflow("progress", self.path, "--previous", old)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("hair/Locks/spatial 8/10", result.stdout)
        self.assertIn("待補證 0", result.stdout)

    def test_local_review_and_publication_readback(self):
        self.card["review"]["delivery.publish"]["issues"] = None
        self.assertEqual(self.result(), 0)
        self.assertEqual(self.workflow("check", self.path, "--phase", "publish").returncode, 1)
        self.card["review"]["delivery.publish"]["issues"] = []
        self.result()
        self.assertEqual(self.workflow("check", self.path, "--phase", "publish").returncode, 0)

    def test_pre_repair_and_per_defect_history(self):
        item = "motion/Roll"
        self.card["review"][item]["issues"] = ["slips", "clips"]
        self.card["repair_defects"] = {item: {"slip": "slips", "clip": "clips"}}
        self.result()
        def prepare(r, defect, method, *extra):
            return self.workflow("pre-repair", self.path, item, defect, r, "--method", method,
                                 "--condition", "peak", "--target", "zero visible slips", "--begin", *extra)
        def record(r, defect, result):
            return self.workflow("record-round", self.path, item, r, result, "--defect", defect,
                                 "--note", "same frames", "--alternative", "changed binding",
                                 "--evidence", self.path.parent / "render")
        self.assertEqual(record("1", "slip", "no_improvement").returncode, 2)
        for r in ["1", "2", "3"]:
            extra = []
            if r == "3":
                self.assertEqual(prepare(r, "slip", "method 3").returncode, 1)
                basis = self.path.parent / "cause"
                basis.write_text("mount mismatch")
                extra = ["--basis", basis]
            self.assertEqual(prepare(r, "slip", "method " + r, *extra).returncode, 0)
            self.assertEqual(record(r, "slip", "no_improvement").returncode, 0)
            if r == "1":
                self.assertEqual(prepare("2", "slip", "method 1").returncode, 1)
            if r == "3":
                self.assertEqual(prepare(r, "clip", "new rig").returncode, 0)
                self.assertEqual(record(r, "clip", "improved").returncode, 0)
        self.assertEqual(record("3", "slip", "no_improvement").returncode, 0)
        self.assertEqual(prepare("4", "slip", "method 4").returncode, 1)
        for cmd in ["check", "progress"]:
            report = self.workflow(cmd, self.path)
            self.assertIn("motion/Roll｜3｜slip slips｜3｜method 3 / no_improvement｜跳過此缺陷", report.stdout)
            self.assertIn("motion/Roll｜3｜clip clips｜0", report.stdout)
        reopen = ["--reopen", "new rig binding", "--basis", basis]
        self.assertEqual(prepare("4", "slip", "method 4", *reopen).returncode, 1)
        basis.write_text("updated rig")
        self.assertEqual(prepare("4", "slip", "method 4", *reopen).returncode, 0)
        self.assertEqual(record("4", "slip", "improved").returncode, 0)
        self.assertIn("motion/Roll｜4｜slip slips｜0", self.workflow("progress", self.path).stdout)

    def test_legacy_rounds_count_only_toward_part_total(self):
        rounds = [dict(item="coat", round=str(i), result="no_improvement", evidence="old comparison")
                  for i in range(4)]
        state = gate.adjustment_status(rounds)["coat"]
        self.assertEqual(state, {"total": 4, "unassigned": 4, "defects": {}})
        rounds.append(dict(item="coat", defect="hem", round="5", result="no_improvement", evidence="hem hit"))
        self.assertEqual(gate.adjustment_status(rounds)["coat"]["defects"]["hem"]["streak"], 1)

    def test_pending_integration_requires_bound_readback_and_blocks_closure(self):
        key = "motion/Roll"
        self.card["pending_integration"] = {key: dict(coverage="full cycle",
            outputs=["branch.glb"], readback=["render"])}
        with self.assertRaisesRegex(ValueError, "outputs"):
            self.result()
        output = self.path.parent / "branch.glb"
        output.write_bytes(b"export")
        self.card["evidence"][output.name] = gate.digest(output)
        self.assertEqual(self.result(), 1)
        old = self.path.with_name("before-integration.json")
        old.write_bytes(self.path.read_bytes())
        self.assertIn("已驗待整合 1", self.workflow("progress", self.path).stdout)
        del self.card["pending_integration"]
        self.assertEqual(self.result(), 0)
        self.assertIn("本輪新增結案 1 motion/Roll", self.workflow("progress", self.path, "--previous", old).stdout)

    def test_roll_playback_scopes_contact_and_phase_requirements(self):
        roll = self.card["review"]["motion/Roll"]
        self.assertEqual(roll["temporal"]["minimum"], 8)
        self.assertNotIn("逐幀", "".join(roll["criteria"] + [roll["temporal"]["target"]]))
        self.assertEqual(self.card["review"]["motion/chr_run"]["temporal"]["minimum"], 9)
        base = self.path.parent
        scan, review = base / "scan.json", base / "playback.json"
        model = gate.digest(base / "candidate")
        data = dict(sha256=model, pairs=[["strap", "body"]], clips={"chr_roll_dodge": [[4]], "chr_run": [[0]]})
        scan.write_text(json.dumps(data))
        row = dict(clip="chr_roll_dodge", result="clear", note="Full cycle reviewed at normal speed",
                   evidence="render", evidence_sha256=gate.digest(base / "render"))
        def assess():
            review.write_text(json.dumps(dict(scan_sha256=gate.digest(scan), model_sha256=model, roll_playback=[row])))
            return self.workflow("contacts", scan, "--review", review).returncode
        self.assertEqual(assess(), 0)
        row["result"] = "visible_defect"
        self.assertEqual(assess(), 1)
        row["result"] = "clear"
        data["clips"]["chr_run"] = [[4]]
        scan.write_text(json.dumps(data))
        self.assertEqual(assess(), 1)
        row["clip"] = "chr_run"
        self.assertEqual(assess(), 2)

    def test_contact_sides_require_matching_evidence(self):
        base = self.path.parent
        scan, review = base / "scan.json", base / "side.json"
        scan.write_text(json.dumps({"sha256":gate.digest(base / "candidate"),
                                   "pairs":[["coat","body"],["coat","coat"]],
                                   "clips":{"run":[[3,0]]}}))
        self.assertEqual(self.workflow("contacts", scan).returncode, 1)
        row = dict(clip="run", frame=0, pair=["coat","body"], note="Inspected section",
                   evidence="render", evidence_sha256=gate.digest(base / "render"))
        for result, expected in (("inner_local",0), ("unknown",1), ("large_overlap",1), ("outer_crossing",1)):
            record = dict(scan_sha256=gate.digest(scan), model_sha256=gate.digest(base / "candidate"),
                          observations=[dict(row,result=result)])
            review.write_text(json.dumps(record))
            self.assertEqual(self.workflow("contacts", scan, "--review", review).returncode, expected)
        data=json.loads(scan.read_text());data["clips"]["run"][0][1]=1
        scan.write_text(json.dumps(data))
        self.assertEqual(self.workflow("contacts", scan, "--review", review).returncode, 2)
        record["scan_sha256"]=gate.digest(scan);record["observations"][0]["result"]="inner_local"
        review.write_text(json.dumps(record))
        self.assertEqual(self.workflow("contacts", scan, "--review", review).returncode, 1)
