"""Shape the shirt neckline around the actual fitted throat and upper sternum."""
import bpy,bmesh,math
from pathlib import Path
s=bpy.context.scene;unit=1.78/679;anatomy=bpy.data.objects['Kairos | editable fitting anatomy'];c=bpy.data.collections['Wardrobe | painted neckline']
for ob in list(c.objects):bpy.data.objects.remove(ob,do_unlink=True)
neck=anatomy.copy();neck.data=anatomy.data.copy();neck.name='Kairos | throat and upper sternum';c.objects.link(neck)
bm=bmesh.new();bm.from_mesh(neck.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<1.395 or abs(v.co.x)>.125],context='VERTS');bm.to_mesh(neck.data);bm.free()
blouse=bpy.data.objects['Linen | lace-up shirt'];me=blouse.data
for j in range(50):
    t=j/49
    for i in range(81):
        ang=2*math.pi*i/80;front=max(0,math.cos(ang))
        v=me.vertices[j*81+i]
        # Recede the front throat opening to the collarbones and point of the placket.
        shift=(10.0*front**3+8*front**16)*(1-t)**8
        v.co.z-=unit*shift
        if t<.36:v.co.y-=unit*.6*front*(1-t/.36)
for f in me.polygons:
    for li in f.loop_indices:
        v=me.vertices[me.loops[li].vertex_index];x=v.co.x/unit;h=684-v.co.z/unit
        y=141+(min(36,max(0,h-141)) if h<177 else 22+5*math.sin((h-177)*.075))
        if h<141:y=h
        # Keep the lace motif at center; continue ivory cloth into the shirt sides.
        x=320+18*math.tanh(x/18)
        me.uv_layers.active.data[li].uv=(x/640,1-y/700)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
