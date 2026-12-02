"""Bind Blender action slots to their authored targets for offline playback."""
from collections import defaultdict

import bpy
from bpy_extras.anim_utils import action_get_channelbag_for_slot


def clip_bindings(targets, find_unassigned):
    bindings = defaultdict(dict)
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
    for target, slot in bindings[action].items():
        data = target.animation_data_create()
        data.action = action
        data.action_slot = slot
    bpy.context.view_layer.update()
