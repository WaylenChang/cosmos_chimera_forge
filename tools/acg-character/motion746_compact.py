"""Test shortened working shafts against measured strike targets, with no body track reuse."""
import json
from pathlib import Path
import numpy as np
import motion746_prop as prop
import motion493_prop as hammer
import motion746_mass as mass
from unittest.mock import patch
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
BASE=mass.ROOT.parent
OUT=mass.ROOT/'compact'
OUT.mkdir(exist_ok=True)
def geometry(k,d=.305):
    x,c,f=prop.geometry(k)
    hk=prop.model(k)==prop.shared.hammer
    h=.8244048119762132 if hk else 1.0408677778115756
    x=x.copy()
    x[x[:,1]>.45-prop.SHIFT,1]+=d+prop.RIGHT-h
    return x,c,f
def targets():
    d=json.loads((BASE/'motion742/body/events.json').read_bytes())
    target={k:np.array(v['contact']['face_point_m']) for k,v in d.items()}
    keys={k:v['contact']['index_120'] for k,v in d.items()}
    for k,i in [(prop.FRONT,16),(prop.SWEEP,18)]:
        q=np.load(BASE/'motion506/body'/f'{k}_prop.npz')
        j=int(np.argmin(abs(q['time']-i/30)))
        assert abs(q['time'][j]-i/30)<1e-6
        target[k]=q['origin'][j]+q['rotation'][j]@hammer.face()
        keys[k]=i*4
    return target,keys
def compact(d):
    with patch.object(mass,'geometry',lambda k: geometry(k,d)):
        masses={k:mass.estimate(clip)for k,clip in [('hammer',prop.FRONT),('axe',prop.BLOCK)]}
    target,keys=targets()
    cases={}
    for k,i in keys.items():
        src=mass.ROOT/('wide' if k in prop.EVENT else 'firm742')
        pos=np.load(src/(k+'_targets.npz'))
        q=np.load(max((src/'body').glob(k+'_*.npz'),key=lambda path:path.stat().st_size))
        o=q['origin'][i];M=q['rotation'][i];x,c,f=geometry(k,d)
        h=x[x[:,2]>x[:,2].max()-.0001]
        local=.5*(h.min(0)+h.max(0))
        y=o+M@local
        old=o+M@prop.mark(k)
        def s(b):return pos['Right'+b][i]
        a,e,w=map(s,('UpperArm','LowerArm','Hand'))
        length=np.linalg.norm(a-e)+np.linalg.norm(e-w)
        grip=np.array([0,prop.RIGHT,0])
        wrist_offset=np.linalg.norm(grip-prop.palm(-1)[0])
        reach=np.linalg.norm(local-grip)+wrist_offset+length
        need=np.linalg.norm(target[k]-a)
        # A lower bound only. Ignores wrist, leading face alignment, elbow limits, hips, rear arm.
        lower=max(0,need-reach)
        def residual(z):
            N=R.from_rotvec(z[:3]).as_matrix()@M
            axes=[]
            for side,sign,j in [('Right',-1,3),('Left',1,4)]:
                shoulder=pos[side+'UpperArm'][i]
                offset=R.from_rotvec([0,z[j],0]).apply(prop.palm(sign)[0])
                req=target[k]+N@(offset-local)-shoulder
                axes.append(max(0,np.linalg.norm(req)-length))
            return np.r_[axes,.00005*z]
        opt=least_squares(residual,np.zeros(5),bounds=(-np.pi,np.pi),max_nfev=90)
        miss=np.linalg.norm(opt.fun[:2])
        cases[k]=dict(key=i,target_m=target[k].tolist(),wide_face_m=old.tolist(),short_face_m=y.tolist(),compact_change_m=float(np.linalg.norm(y-old)),wide_target_error_m=float(np.linalg.norm(old-target[k])),compact_target_error_m=float(np.linalg.norm(y-target[k])),shoulder_to_target_m=need,upper_lower_m=length,palm_offset_m=wrist_offset,max_reach_m=reach,minimum_unreachable_m=lower,optimized_unconstrained_residual_m=miss)
        print(k,round(d,3),'estimated bounds mm',int(lower*1000),int(miss*1000),'wide error mm',int(1000*np.linalg.norm(old-target[k])))
    return dict(mass=masses,cases=cases)
if __name__=='__main__':
    results={int(1000*d):compact(d) for d in (.25,.305,.35)}
    (OUT/'reach.json').write_text(json.dumps(results,indent=1))
    print([(k,[round(r['front_gap_mm'])for r in v['mass'].values()]) for k,v in results.items()])
