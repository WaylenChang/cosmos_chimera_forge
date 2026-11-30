"""Export the Kairos skeleton and compatible gameplay actions for engine retargeting."""
from pathlib import Path
import json,struct,bpy
s=bpy.context.scene
rig=bpy.data.objects['Kairos | pose rig']
clips={a.name for a in bpy.data.actions if a.name.startswith('chr_')}
for a in list(bpy.data.actions):
    if a.name not in clips:bpy.data.actions.remove(a)
# Remove display and geometry in memory so sampling only evaluates the exported skeleton.
for o in list(bpy.data.objects):
    if o!=rig:bpy.data.objects.remove(o,do_unlink=True)
rig.select_set(True)
bpy.context.view_layer.objects.active=rig
p=Path(bpy.data.filepath).with_name('Kairos-actions.glb')
bpy.ops.export_scene.gltf(filepath=str(p),use_selection=True,export_animation_mode='ACTIONS',
    export_frame_range=False,export_force_sampling=True,export_anim_single_armature=True,
    export_def_bones=False,export_rest_position_armature=True,export_extras=True)
raw=p.read_bytes();n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n])
assert {a['name'] for a in doc['animations']}==clips
assert set(b.name for b in rig.data.bones)<={node['name'] for node in doc['nodes']}
print('Verified',len(clips),'action names and',len(rig.data.bones),'joints')
