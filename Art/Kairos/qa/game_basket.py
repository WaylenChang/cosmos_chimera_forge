"""Check deformed hand surfaces against the modeled basket interior."""
import bpy, numpy as np,json
from pathlib import Path
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];dg=bpy.context.evaluated_depsgraph_get()
ch=r.pose.bones['Chest'];unit=1.78/679;report={}
for name in ('walk','run','roll_dodge','knockdown','getup','crouch','jump','attack','block','fish_cast','fish_wait','fish_reel'):
    a=bpy.data.actions['chr_'+name];r.animation_data.action=a;bad=[]
    for fr in range(1,int(a.frame_range[1])+1):
        s.frame_set(fr)
        for side in 'LR':
            o=bpy.data.objects['Forearm and hand.'+side].evaluated_get(dg)
            m=np.array(ch.bone.matrix_local@ch.matrix.inverted()@r.matrix_world.inverted()@o.matrix_world)
            v=o.data.vertices;arr=np.empty(len(v)*3,np.float32);v.foreach_get('co',arr)
            xyz=(arr.reshape(-1,3)@m[:3,:3].T+m[:3,3])/unit
            u=(684-xyz[:,2]-83)/193;valid=(u>.015)&(u<.985)
            bulge=np.sin(np.pi*u)
            radius=(xyz[:,0]/(85+26*bulge-u-1))**2+((xyz[:,1]-84)/(44+11*bulge))**2
            if np.any(valid&(radius<1)):bad.append([fr,side])
    report[name]=bad
print('Basket interior overlaps per clip',{n:len(v) for n,v in report.items()})
(Path(bpy.data.filepath).parent/'qa'/'basket-clearance.json').write_text(json.dumps(report))
