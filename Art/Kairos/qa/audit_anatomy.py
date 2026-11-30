"""Measurements from reopened geometry and evaluated animation, in millimetres."""
import bpy,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];p=r.pose.bones;u=1.78/679;dg=bpy.context.evaluated_depsgraph_get()
tag=Path(bpy.data.filepath).stem
report={}
def xyz(mesh):
    a=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',a);return a.reshape(-1,3)
report['leg_segments_m']={side:[(r.data.bones['Thigh.'+side].head_local-r.data.bones['Shin.'+side].head_local).length,(r.data.bones['Shin.'+side].head_local-r.data.bones['Foot.'+side].head_local).length] for side in 'LR'}
probes={side:[] for side in 'LR'}
for o in s.objects:
    if o.name.startswith('Deck | chevron tread.'):
        side=o.name.split('tread.')[1][0];probes[side].append(o)
def tread(side):
    allpoints=[]
    for o in probes[side]:
        e=o.evaluated_get(dg);a=xyz(e.data);m=np.array(e.matrix_world);v=a@m[:3,:3].T+m[:3,3]
        # Lowest point of each rubber tread block, covering heel, toe, and both edges.
        allpoints.append(v[:,2].min()*1000)
    return min(allpoints),max(allpoints)
stance='idle talk_idle talk_gesture block sneak_idle crouch backpack_open command_point command_recall command_attack item_use_self item_use_other field_deploy summon recall victory fish_cast fish_reel fish_wait pet_xs pet_s pet_m pet_l pet_xl'.split()
report['standing_treads_mm']={}
for name in stance:
    ac=bpy.data.actions['chr_'+name];r.animation_data.action=ac;heights=[]
    for fr in range(int(ac.frame_range[0]),int(ac.frame_range[1])+1):
        s.frame_set(fr);heights.append([*tread('L'),*tread('R')])
    heights=np.array(heights);report['standing_treads_mm'][name]=[len(heights),round(float(heights.min()),3),round(float(heights.max()),3)]
report['movement_min_mm']={}
for name in ('walk','run','jump','sneak_move','attack','hit_react','throw_cube','throw_card','throw_bead'):
    ac=bpy.data.actions['chr_'+name];r.animation_data.action=ac;zz=[]
    for fr in range(int(ac.frame_range[0]),int(ac.frame_range[1])+1):
        s.frame_set(fr);zz.append(min(tread('L')[0],tread('R')[0]))
    report['movement_min_mm'][name]=[round(min(zz),3),round(max(zz),3)]
head=next(o for o in s.objects if o.name.startswith('04 •'));me=head.data;t=BVHTree.FromPolygons([v.co for v in me.vertices],[f.vertices[:] for f in me.polygons])
def depth(x,h):return -t.ray_cast(Vector((x*u,-1,(684-h)*u)),Vector((0,1,0)))[0].y*1000
report['nose_midline_prominence_mm']={h:round(depth(0,h)-.5*(depth(-4,h)+depth(4,h)),2) for h in (40,46,50,52,54,58,61,63)}
report['cheek_p95_second_difference_mm']=[]
for sg in (-1,1):
    field=np.array([[depth(sg*x,h) for x in np.arange(10,19,.5)] for h in np.arange(61,76,.5)])
    report['cheek_p95_second_difference_mm'].append(round(float(np.percentile(np.abs(np.diff(field,n=2,axis=0)),95)),4))
out=Path(bpy.data.filepath).parent/'qa'/(tag+'-audit.json');out.write_text(json.dumps(report,indent=2,default=float));print(report)

