"""Bind Blender action slots to their authored targets for offline playback."""
from collections import defaultdict

import bpy
from bpy_extras.anim_utils import action_get_channelbag_for_slot


class ClipBindings(defaultdict):
    def __init__(self):
        super().__init__(dict)
        self.property_defaults = {}

    def capture_properties(self):
        # A driver can outlive its source action when the next clip omits its channel.
        paths = defaultdict(set)
        for action, targets in self.items():
            for target, slot in targets.items():
                bag = action_get_channelbag_for_slot(action, slot)
                if bag:
                    paths[target].update(curve.data_path for curve in bag.fcurves
                                         if curve.data_path.startswith('["'))
        for target, animated in paths.items():
            values = {key: value for key, value in target.items()
                      if isinstance(value, (bool, int, float))
                      and f'["{bpy.utils.escape_identifier(key)}"]' in animated}
            if values:
                # A later pass may add channels while an earlier pose is active.
                defaults = self.property_defaults.setdefault(target, {})
                for key, value in values.items():
                    defaults.setdefault(key, value)

    def restore_properties(self):
        for target, values in self.property_defaults.items():
            changed = False
            for key, value in values.items():
                if target[key] != value:
                    target[key] = value
                    changed = True
            if changed:
                target.update_tag()


def clip_bindings(targets, find_unassigned):
    bindings = ClipBindings()
    for target in targets:
        data = target.animation_data
        if not data:
            continue
        # Importers often leave the first clip active as well as on an NLA strip.
        entries = [(strip.action, strip.action_slot)
                   for track in data.nla_tracks
                   for strip in track.strips if strip.action]
        entries.append((data.action, data.action_slot))
        for action, slot in entries:
            if action and slot:
                bindings[action][target] = slot
        data.use_nla = False
        data.action = None

    if find_unassigned:
        rigs = [obj for obj in targets if isinstance(obj, bpy.types.Object) and obj.type == "ARMATURE"]
        for action in bpy.data.actions:
            for slot in action.slots:
                if slot in bindings.get(action, {}).values() or slot.target_id_type != "OBJECT":
                    continue
                bag = action_get_channelbag_for_slot(action, slot)
                paths = {curve.data_path for curve in bag.fcurves} if bag else set()
                matches = []
                for rig in rigs:
                    if rig in bindings.get(action, {}):
                        continue
                    if not any(path.startswith("pose.bones[") for path in paths):
                        continue
                    try:
                        for path in paths:
                            rig.path_resolve(path)
                    except ValueError:
                        continue
                    matches.append(rig)
                named = [rig for rig in matches if slot.identifier == "OB" + rig.name]
                if len(named or matches) == 1:
                    bindings[action][(named or matches)[0]] = slot
    bindings.capture_properties()
    return bindings


def set_clip(bindings, action, transforms, poses, shapes):
    for target, matrix in transforms.items():
        if target.animation_data:
            target.animation_data.action = None
        target.matrix_basis = matrix
    for bone, matrix in poses.items():
        bone.matrix_basis = matrix
    for target, values in shapes.items():
        if target.animation_data:
            target.animation_data.action = None
        for key, value in zip(target.key_blocks, values):
            key.value = value
    bindings.restore_properties()
    for target, slot in bindings[action].items():
        data = target.animation_data_create()
        data.action = action
        data.action_slot = slot
    bpy.context.view_layer.update()
