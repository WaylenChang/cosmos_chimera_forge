"""Fit independent digit flexion to the actual taper using 428 hand surfaces."""
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion787_fit import OUT as source,m,STAGE,bind
from motion430_fist import surface,deform,candidates,intersections
from motion787_body import SPEC
from motion429_hands import LINKS
OUT=source.with_name('motion789')
def fingers(side,kind):
    s=1 if side=='Left' else -1
    g=receipt['grips'][kind][side]
    hand=side+'Hand'
    T=np.eye(4)
    T[:3,:3]=g['frame']
    T[:3,3]=g['center']
    T[:3,3]-=T[:3,:3]@B[hand][:3,3]
    handmat=T@B[hand]
    tri,labels,groups,x=surface(d,a,side)
    rest={k:np.linalg.inv(B[par[k]])@B[k] for k in g['digits']}
    bound={k:np.linalg.inv(B[k]) for k in groups}
    base={k:R.from_quat(val).as_matrix() for k,val in g['digits'].items()}
    print(side,kind,set(groups)-set(base))
    def evaluate(am):
        world={hand:handmat.copy()}
        out={}
        for i,name in enumerate(['Thumb','Index','Middle','Ring','Little']):
            for j,seg in enumerate(LINKS):
                k=side+name+seg
                r=rest[k].copy()
                bend=am[i]*([.48,.34,.18][j])
                local=B[par[k]][:3,:3]
                adjust=R.from_euler('z',-s*bend,degrees=True).as_matrix()
                r[:3,:3]=local.T@adjust@local@base[k]
                world[k]=world[par[k]]@r
                out[k]=R.from_matrix(r[:3,:3]).as_quat()
        skin=deform(groups,{k:(world[k]@bound[k] if k in world else T) for k in groups},len(x))
        pts=skin[tri]
        v=np.stack([*pts.transpose(1,0,2),pts.mean(1),(pts[:,0]+pts[:,1])/2,(pts[:,1]+pts[:,2])/2,(pts[:,0]+pts[:,2])/2],axis=1)
        y=v[:,:,1]
        radius=12+(y+116.5)*4.1/232.5 if kind=='sword' else 17.45-np.maximum(0,y-7.9)*.78/369.6
        delta=np.hypot(v[:,:,0],v[:,:,2])-radius
        gap=[delta[np.char.startswith(labels,name)].min() for name in ['Thumb','Index','Middle','Ring','Little','Hand']]
        return np.array(gap),out,skin
    offsets=np.zeros(5)
    print('baseline',np.round(evaluate(offsets)[0],2))
    for _ in range(4):
        gap=evaluate(offsets)[0][:5]
        derivative=(evaluate(offsets+.15)[0][:5]-gap)/.15
        offsets+=np.clip((.32-gap)/derivative,-4,4)
    for frac in [1,.92,.83,.75,.66,.5,0]:
        gap,out,skin=evaluate(offsets*frac)
        bad=intersections(skin,tri,labels,candidates(skin,tri))
        print(frac,np.round(offsets*frac,2),np.round(gap,2),dict(bad))
        if not bad:break
    assert not bad and frac>0
    return out
if __name__=='__main__':
    _,d,a=m.read(STAGE/m.MODEL)
    B,inv,par,core=bind()
    receipt=json.loads((source/'fit.json').read_bytes())
    OUT.mkdir(exist_ok=True)
    edits={}
    for kind in ['sword','hammer']:
        edits[kind]={}
        for side in ['Left','Right']:edits[kind].update(fingers(side,kind))
    for k,(kind,n,e) in SPEC.items():
        q=dict(np.load(source/(k+'.npz')))
        for bone,val in edits.get(kind,{}).items():q[bone]=np.tile(val,(len(q['time']),1))
        np.savez(OUT/(k+'.npz'),**q)
        (OUT/(k+'.metrics.json')).write_bytes((source/(k+'.metrics.json')).read_bytes())
