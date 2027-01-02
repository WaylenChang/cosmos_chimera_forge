"""Export every key and half key in all 36 flagged clips. Label individual peak groups."""
from common_l import *
def read_json(f):return json.loads(f.read_bytes())
def third(v):return np.diff(v,n=3,axis=0)*1000
def tags(w,k,e):
    ts=beats(e)
    if k==w.roles[WH]:
        ts=[a+t for r,a,b in e['phases'] for t in beats(w.templates[r])]
    return ts

def trace(w,k,x,e,ref=None):
    p,q,o,m=dense(x);g=footprint(p,q)
    if ref is None:ref=g
    tip=w.tip((p[:,1],q,o,m),e['event'].get('face',1))
    v=np.diff(tip,axis=0)*240
    def pad(s):return np.r_[s,s[-1]]
    speed=pad(norm(v))
    omegaW=pad(norm(R.from_matrix(m[1:]@transpose(m[:-1])).as_rotvec())*240)
    data={'tipSpeedMps':speed,'shaftRadSec':omegaW,'tipTurnMps':np.r_[0,norm(np.diff(v,axis=0)),0]}
    part=[13,14,36,37]
    for name,j in zip(('rearElbow','rearWrist','guideElbow','guideWrist'),part):
        for i,axis in enumerate('XYZ'):data[name+axis]=p[:,j,i]
    for i,axis in enumerate('XYZ'):data['tip'+axis]=tip[:,i]
    for j,side in [(14,'rear'),(37,'guide')]:
        relative=transpose(q[:,j-1])@q[:,j]
        data[side+'HalfStepDeg']=pad(np.degrees(norm(R.from_matrix(relative[1:]@transpose(relative[:-1])).as_rotvec())))
    for label,(shoe,mask,index,gap),(v0,old,anchor,d0) in zip(('left','right'),g,ref):
        data[label+'GapMm']=gap*1000
        data[label+'Loaded']=np.r_[mask,False].astype(int)
        data[label+'DriftMm']=np.r_[norm(slips(shoe,index))*mask*1000,0]
        data[label+'OldMaskMm']=np.r_[norm(slips(shoe,anchor))*old*1000,0]
    a=spikes(x)
    root=norm(third(p[::2,1]))
    rel=norm(third(p[::2,part]-p[::2,1,None])).max(1)
    for key,values in [('armD3Mm',a.max(1)),('hipD3Mm',root),('relativeD3Mm',rel)]:
        arr=np.full(len(p),np.nan);arr[2:-3:2]=values;data[key]=arr
    return data,g

def run():
    cache={}
    ledger=[];clips=[]
    selected=json.loads((ROOT_L/'plan.json').read_bytes())
    for row in selected:
        stem,k=row['stem'],row['name']
        if (stem,k) in cache:continue
        w=config(stem);x,e=read(w,k);y,_=read(w,k,True)
        a,f=trace(w,k,x,e);b,g=trace(w,k,y,e,f)
        t=beats(e)
        for beat in t:
            u=slice(2*beat-6,2*beat+6)
            for field in ('tipSpeedMps','tipX','tipY','tipZ','shaftRadSec'):
                # locked_l verifies the raw streams bit for bit. Computing
                # velocity on interpolated transforms adds machine roundoff.
                assert np.max(abs(a[field][u]-b[field][u]))<1e-11
        if k=='parry':
            for u,v in zip(x,y):assert np.array_equal(u[55:],v[55:])
        native=[]
        for j in range(len(a['tipX'])):
            r=dict(stem=stem,name=k,tick=j/2,seconds=j/240,beat=int(j/2 in t))
            for version,values in [('K',a),('L',b)]:
                for label,arr in values.items():
                    r[version+'_'+label]=round(float(arr[j]),8) if np.isfinite(arr[j]) else ''
            ledger.append(r)
            if j%2==0:
                pair=[]
                for u in (a,b):
                    d=u['armD3Mm'][j]
                    pair.append([round(float(u[key][j]),5) for key in ['tipSpeedMps','shaftRadSec']]+
                                [round(float(d),5) if np.isfinite(d) else None,round(float(u['rearHalfStepDeg'][j]),5)])
                native.append(pair)
        cache[stem,k]=True
        clips.append(dict(name=k,stem=stem,events=t,track=native))
    assert len(clips)==6
    print('Raw samples',len(ledger))
    table(ROOT_L/'frame-samples.csv',ledger)
    dump(ROOT_L/'traces.json',clips)
if __name__=='__main__':run()
