"""Offline tests for the project handoff checker."""

import unittest

from check_guidance import check, links


class GuidanceTests(unittest.TestCase):
    def test_renaming_link_label_preserves_route(self):
        def index(label):
            return {"AGENTS.md": list(links("AGENTS.md", f"[{label}](MEMORY.md)"))}
        self.assertEqual(check(index("Now"), index("Earlier")), [])

    def test_replacement_does_not_hide_old_route(self):
        old = {"AGENTS.md": ["MEMORY.md"]}
        new = {"AGENTS.md": ["AGENTS.md"]}
        self.assertEqual(len(check(new, old)), 1)

    def test_missing_anchor_and_target(self):
        refs = ["MEMORY.md#missing-test-anchor", "docs/missing-test-page.md"]
        self.assertEqual(len(check({"AGENTS.md": refs}, {})), 2)

    def test_resolve_local_path_and_skip_external_material(self):
        text = ("[Guide](../../../MEMORY.md) [Site](https://example.org/) "
                "[Local receipt](../../../Art/_incoming/sample.json)")
        self.assertEqual(list(links("docs/pipeline/characters/sample.md", text)),
                         ["MEMORY.md"])

    def test_no_parent_access(self):
        with self.assertRaises(ValueError):
            list(links("AGENTS.md", "[Parent](../sample.md)"))
