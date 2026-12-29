"""Bare surface/contact and axial roll screen on new clips."""
import json, sys, numpy as np
from motion787_body import m,STAGE,OUT,SPEC,ik,hammer,dual,unit
from motion434_screen import fk,skin_mesh
from motion732_skin import regions,hits,deform_blocks
from motion462_verify import overlap
from motion430_fist import intersections,candidates,surface,deform
import motion746_prop as grip
def screen(k):
 kind,n,e=SPEC[k]
 q=dict(np.load(OUT/(k+'.npz')))
 nodes,delta=fk(d,a,q)
 parts={'sword':ik.prop.geometry(),'hammer':hammer.geometry('chr_atk_melee_front'),'dual':dual.geometry()['right']}
 geom=parts[kind]
 log={'source':m.digest(OUT/(k+'.npz')),'skin':{},'weapon':{},'digits':{},'roll':{},'gaps':{}}
 matrices=np.stack([delta[b][:,:3,:] for b in names],1)
 samples=sorted(set([0,4*n,4*(e or n//2),*range(0,4*n,4 if '--dense' in sys.argv else 16)]))
 log['frames120']=samples
 for s,side in [(1,'Left'),(-1,'Right')]:
    u,v,z=[nodes[side+b][:,:3,3] for b in ['UpperArm','LowerArm','Hand']]
    f=unit(z-v)
    rad=unit(u-v-f*((u-v)*f).sum(1)[:,None])
    p=delta[side+'LowerArm'][:,:3,2]
    angle=np.rad2deg(np.arctan2(s*(np.cross(rad,p)*f).sum(1),(rad*p).sum(1)))
    log['roll'][side]=np.round([angle.min(),angle.max(),abs(np.diff(angle)).max()],2).tolist()
    tri,lab,g,pts=surfaces[side]
    for i in samples:
        vert=deform(g,{key:delta[key][i] for key in g},len(pts))
        issues=intersections(vert,tri,lab,candidates(vert,tri))
        if issues:log['digits'][side+str(i)]=dict(issues)
 for i in samples:
    v=deform_blocks(matrices[i],j,w,x)
    cross=hits(v,blocks,checks)
    if cross:log['skin'][i]=cross
    for prefix in (['','left_'] if kind=='dual' else ['']):
        local=(v-q[prefix+'origin'][i])@q[prefix+'rotation'][i]
        cross=overlap(local,faces,labels,geom)
        if cross:log['weapon'][prefix+str(i)]=cross
        for s,side in [(1,'Left'),(-1,'Right')]:
            if kind=='dual' and (s==1)!=bool(prefix):continue
            y={'dual':0,'sword':-.052*s,'hammer':-.245 if s==1 else .081}[kind]
            r={'dual':.0157,'sword':ik.prop.GRIP,'hammer':grip.GRIP}[kind]
            if kind=="hammer":r=.01745-max(0,y-.0079)*.00078/.3696
            for finger in ['Thumb','Index','Middle','Ring','Little']:
                name=side+finger
                pts=local[indices[name]]
                pts=pts[abs(pts[:,1]-y)<.052]
                if kind=="dual":r=.01568+(pts[:,1]+.0587)*.00294/.122
                gap=1000*(np.linalg.norm(pts[:,[0,2]],axis=1)-r).min()
                log['gaps'][name]=max(round(gap,3),log['gaps'].get(name,-100))
 print(k,log['roll'],[(key,len(log[key]),next(iter(log[key].values()),{})) for key in ['skin','weapon','digits'] if log[key]],round(max(log['gaps'].values()),2),flush=True)
 (OUT/(k+'.audit.json')).write_text(json.dumps(log,indent=1,default=int))
if __name__=='__main__':
 _,d,a=m.read(STAGE/m.MODEL)
 names,x,_,_,faces,j,w=skin_mesh(d,a)
 labels=np.asarray(names)[j[np.arange(len(j)),w.argmax(1)]]
 blocks,checks=regions(names,faces,j,w,x)
 surfaces={s:surface(d,a,s) for s in ['Left','Right']}
 indices={s+f:np.flatnonzero(np.char.startswith(labels,s+f)) for s in surfaces for f in ['Thumb','Index','Middle','Ring','Little']}
 for k in SPEC:
    if not [v for v in sys.argv[1:] if not v.startswith('--')] or any(v in k for v in sys.argv[1:]):screen(k)
