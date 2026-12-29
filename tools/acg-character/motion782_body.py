"""Independent 428 from the screen measurements of 780 and the 603 arm study."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from hashlib import sha256
import csv,json
import numpy as np
from scipy.interpolate import PchipInterpolator as P
from motion732_body import clone
import motion603_body as rig
import motion747_prop as prop
from motion747_prop import K

N=34
EVENT=16
OUT=rig.BASE/'motion782'
OUT.mkdir(exist_ok=True)
BASE=rig.BASE
clock=np.arange(133)/4
contract=json.loads((BASE/'motion747/body/events.json').read_bytes())
assert contract['frame']==EVENT and contract['frames']==N
GOAL=np.asarray(contract['muzzle'])
def study(k):
    assert k==K
    primary=BASE/'motion780/observations.csv'
    source=BASE/'motion603/landmarks.json'
    rows=list(csv.DictReader(primary.open(encoding='utf-8-sig')))
    assert all(x['clip']==K and not x['near_wrist'] for x in rows)
    J=lambda name:np.array([x[name].split()for x in rows],float)
    head,near,hip,ankle,rear,front,target=[J(z)for z in ('head','near_shoulder','hip','near_ankle','tube_rear','tube_front','target_region')]
    pointing=target-near
    assert np.all(pointing[:,0]>0)and np.all(pointing[:,1]<0)
    tube=np.degrees(np.arctan2(rear[:,1]-front[:,1],front[:,0]-rear[:,0]))
    span=np.linalg.norm(hip[0]-head[0])
    assert np.ptp(ankle[:,0])<3 and np.ptp(ankle[:,1])<2
    # A stable ankle justifies a planted stance. Preserve relative pitch change,
    # not absolute camera-space elevation. Map the first visible projectile to f16.
    keys=np.array([1,6,10,13,16,18,21,24])
    screen=[int(x['frame30'])for x in rows]
    assert screen[4]==215
    def response(v):
        return P([0,*keys,30,33],[0,*v,0,0])(clock)
    drop=response((head[:,1]-head[0,1])/span)
    bias=response(((hip-ankle)[:,0]-(hip-ankle)[0,0])/span)
    pitch=response(tube-tube[0])
    bend=response((near[:,1]-near[0,1])/span)
    proxy=json.loads(source.read_bytes())['events']['chr_atk_cannon_2h_line'][0]
    samples=[]
    for obs in proxy['observations']:
        r=obs['points']
        a,b=[np.array(r['right_'+j]['xy'],float) for j in ['shoulder','elbow']]
        w=np.array(r['right_wrist']['xy'],float) if 'right_wrist'in r else None
        samples.append(dict(frame=obs['frame'],shoulder=a.tolist(),elbow=b.tolist(),
           wrist=None if w is None else w.tolist(),down=float((b-a)[1]/np.linalg.norm(b-a)),
           lift=None if w is None else float((b-w)[1]/np.linalg.norm(b-w))))
    refkeys=[3,11,16,18,20,21,23,25,27,30]
    assert samples[2]['frame']==134
    down=P([0,*refkeys,33],[0,*[x['down']-samples[0]['down']for x in samples],0])(clock)
    lift=P([0,16,*[t for t,x in zip(refkeys,samples)if x['lift']is not None],31,33],
        [0,0,*[x['lift']for x in samples if x['lift']is not None],0,0])(clock)
    # Facing +Z, right rear grip and left forward grip. A step-free raise,
    # weight settling into the front leg and a small delayed recoil.
    ready=np.array([-.063,.088,.035,4,-10,-5,-28,7,.805,-.008,-.009,2,2])
    def reach(v):return P([0,4,10,16,19,25,30,33],v)(clock)
    brace=reach([0,.11,.68,1,.94,.59,.11,0])
    follow=reach([0,0,0,0,1,.14,0,0])
    X=np.tile(ready,(len(clock),1))
    X[:,0]-=.002*brace+.0004*lift
    X[:,1]+=.001*brace+.002*lift-.002*down
    X[:,2]-=.001*brace+.006*follow-.006*lift
    X[:,3]=4*(1-brace)-1.8*follow
    X[:,4]=-10*(1-brace)+.24*(pitch-pitch[64]*brace)+3.6*follow+1.3*lift
    X[:,5]=-5*(1-brace)-3.6*down-.8*follow
    X[:,6]+=2*brace+3.6*down
    X[:,7]+=3*brace+6*bend-3.4*follow
    X[:,8]-=.031*brace+.054*drop+.005*down
    X[:,9]+=.015*brace-.003*follow
    X[:,10]+=.013+.004*brace+.042*bias-.004*follow
    X[:,11]=2*(1-brace)-.5*follow
    X[:,12]+=5*brace-3*down+2.5*lift
    assert np.max(abs(X[64,3:5]))<1e-7 and np.allclose(X[0],X[-1])
    info=dict(primary=rows,primary_sha256=sha256(primary.read_bytes()).hexdigest(),launch_keys=keys.tolist(),
        angle_deg=tube.tolist(),secondary=proxy['url'],arm_sha256=sha256(source.read_bytes()).hexdigest(),
        supplement=samples,supplement_keys=refkeys,actor=rig.MODEL,controls=X[::4].tolist())
    (OUT/'inputs.json').write_text(json.dumps(info,indent=1))
    return X

def solve():
    from motion782_arm import arms
    raw,doc,arr=rig.read(rig.SRC/'amemori_sumiha.glb')
    assert sha256(raw).hexdigest()==rig.MODEL
    from motion782_create import create
    clone(rig.solve,CLIPS=[K],create=create)(doc,arr)
    q=np.load(OUT/'body'/f'{K}_133.npz')
    tip=q['origin'][64]+q['rotation'][64]@prop.MUZZLE
    line=q['rotation'][64,:,2]
    print('launch',tip,line,'error mm',1000*np.linalg.norm(tip-GOAL))
    assert np.allclose(line,[0,0,1],atol=1e-7)and np.linalg.norm(tip-GOAL)<.00001
    (OUT/'body/events.json').write_text(json.dumps(dict(contract,muzzle=tip.tolist(),direction=line.tolist()),indent=2))
if __name__=='__main__':solve()
