import bpy
from mathutils import Vector
r=bpy.data.objects['Kairos | pose rig']
for o in bpy.context.scene.objects:
 if o.name.startswith(('Deck boot','Gum welt','Deck outsole','Deck | chevron tread.L','Ear.','Eye |','Upper eyelid','Upper orbital','Lower orbital','Brows |')) and not o.name[-3:].isdigit():print(o.name,[g.name for g in o.vertex_groups])
for side in 'LR':
 print(side,[(b.name,tuple(round(v,3) for v in b.head_local),round(b.length,5)) for b in [r.data.bones[n+'.'+side] for n in ('Thigh','Shin','Foot')]])
for name in ('chr_idle','chr_fish_wait','chr_walk','chr_talk_idle'):
 r.animation_data.action=bpy.data.actions[name];bpy.context.scene.frame_set(1)
 print(name,[(side,tuple(round(v,3) for v in r.pose.bones['Foot.'+side].head)) for side in 'LR'])
