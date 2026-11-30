import bpy
r=bpy.data.objects['Kairos | pose rig'];p=r.pose.bones;s=bpy.context.scene
s.frame_set(1);h=p['Hand.R'];inv=h.bone.matrix_local@h.matrix.inverted()
for n in ['Digit5.1.R','Digit5.2.R','Digit5.3.R','Digit1.3.R','Fishing rod']:
 b=p[n];print(n,'rest',tuple(b.bone.head_local),'current',tuple(inv@b.head),tuple(inv@b.tail))
for o in s.objects:
 if o.type=='MESH' and o.visible_get() and not o.name[-3:].isdigit() and not o.name.startswith(('Nail','Rod','Creel','Float','Harness','Hair','Deck |','Reel','Headband','Pocket press')):print(o.name,[m.name for m in o.data.materials])
