"""Offline playback should not inherit a previous action's driver inputs."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


class Target:
    def __init__(self):
        self.animation_data = SimpleNamespace(
            nla_tracks=[], action=None, action_slot=None, use_nla=False)
        self.values = {'heel"lift': 0.25, 'outfit': 0, 'other': 0.75}
        self.update_tag = Mock()

    def animation_data_create(self):
        return self.animation_data

    def items(self):
        return self.values.items()

    def __getitem__(self, key):
        return self.values[key]

    def __setitem__(self, key, value):
        self.values[key] = value


class MotionBindingTest(unittest.TestCase):
    def test_switch_resets_only_animated_properties_on_their_own_target(self):
        action, rest = object(), object()
        rigs = [Target(), Target()]
        slots = [object(), object()]
        curves = [r'["heel\"lift"]', '["other"]']
        bags = {slot: SimpleNamespace(fcurves=[SimpleNamespace(data_path=path)])
                for slot, path in zip(slots, curves)}
        for rig, slot in zip(rigs, slots):
            rig.animation_data.action = action
            rig.animation_data.action_slot = slot
        bpy = SimpleNamespace(
            utils=SimpleNamespace(escape_identifier=lambda s: s.replace('"', r'\"')),
            context=SimpleNamespace(view_layer=SimpleNamespace(update=Mock())))
        anim = SimpleNamespace(action_get_channelbag_for_slot=lambda _, slot: bags[slot])
        path = Path(__file__).resolve().parents[1] / 'acg-character' / 'motion_bindings.py'
        spec = spec_from_file_location('motion_bindings', path)
        module = module_from_spec(spec)
        with patch.dict(sys.modules, {'bpy': bpy, 'bpy_extras.anim_utils': anim}):
            spec.loader.exec_module(module)
        bindings = module.clip_bindings(rigs, False)
        for _ in range(2):
            module.set_clip(bindings, action, dict.fromkeys(rigs), {}, {})
            for target in rigs:
                target.values.update({'heel"lift': 1, 'other': 1, 'outfit': 1})
            bindings.capture_properties()
            module.set_clip(bindings, rest, dict.fromkeys(rigs), {}, {})
            self.assertEqual(rigs[0].values, {'heel"lift': 0.25, 'other': 1, 'outfit': 1})
            self.assertEqual(rigs[1].values, {'heel"lift': 1, 'other': 0.75, 'outfit': 1})
        for rig in rigs:
            self.assertEqual(rig.update_tag.call_count, 2)
