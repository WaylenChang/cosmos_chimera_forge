"""Export every key and half key in all 36 flagged clips. Label individual peak groups."""
from common_k import *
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
    plans=read_json(ROOT_K/'plan.json');ledger=[];events=[];cases=[]
    actors={}
    for r in plans:
        stem=r['stem'];k=r['name']
        if stem not in actors:actors[stem]=config(stem)
        w=actors[stem];x,e=read(w,k);y,_=read(w,k,True)
        t=tags(w,k,e);a,f=trace(w,k,x,e);b,g=trace(w,k,y,e,f)
        diff=spikes(x);now=spikes(y)
        groupsBefore=groups(diff.max(1));groupsAfter=groups(now.max(1))
        protected=set(j for tick in t for j in range(tick-8,tick+9))
        def reason(j,root,limb):
            if e['route']=='def_parry':return 'deflection review'
            if w.family=='hammer' and e['route']=='atk_roll_left' and 201<=j<=205:return 'pre-impact step review'
            if j in protected:return 'strike window'
            if root>=limb*.8:return 'pelvis impulse'
            return 'arm or grip reversal'
        def record(v,d,runs,stage):
            for low,high,idx in runs:
                j=idx+1;local=d[j-1].argmax()
                source=reason(j,v['hipD3Mm'][2*j],v['relativeD3Mm'][2*j])
                window=slice(max(0,2*j-4),2*j+6)
                events.append(dict(case=r['i'],stem=stem,clip=k,stage=stage,first=low+1,last=high,peak=j,
                    joint=['rear elbow','rear wrist','guide elbow','guide wrist'][local],reason=source,
                    nearestBeat=min(t,key=lambda z:abs(z-j)) if t else '',armMm=round(d[idx,local],5),rootMm=round(v['hipD3Mm'][2*j],5),
                    relativeMm=round(v['relativeD3Mm'][2*j],5),tipMps=v['tipSpeedMps'][window].round(3).tolist(),
                    shaftRadSec=v['shaftRadSec'][window].round(3).tolist()))
        record(a,diff,groupsBefore,'J');record(b,now,groupsAfter,'K')
        traces=[]
        for j in range(len(a['tipSpeedMps'])):
            out=dict(case=r['i'],stem=stem,name=k,tick=j/2,seconds=j/240,beat=int(j/2 in t))
            for version,vals in [('J',a),('K',b)]:
                for label,values in vals.items():out[version+'_'+label]=round(float(values[j]),7) if np.isfinite(values[j]) else ''
            ledger.append(out)
        for j in range(size(x)):
            traces.append([round(float(v),4) for v in (a['tipSpeedMps'][2*j],b['tipSpeedMps'][2*j],a['shaftRadSec'][2*j],b['shaftRadSec'][2*j])]+
               ([round(float(diff[j-1].max()),4),round(float(now[j-1].max()),4)] if 1<=j<=len(diff) else [None,None])+
               [round(float(z['leftDriftMm'][2*j:2*j+2].sum()+z['rightDriftMm'][2*j:2*j+2].sum()),5) for z in [a,b]])
        speed=[]
        for beat in t:
            for key in ('tipSpeedMps','shaftRadSec','tipX','tipY','tipZ'):
                u=slice(max(0,beat-7)*2,(beat+7)*2)
                assert np.max(np.abs(a[key][u]-b[key][u]))<1e-7,(stem,k,beat,key)
            speed.append(float(a['tipSpeedMps'][beat*2]))
        worstTip=norm(w.tip(x)-w.tip(y)).max()*1000
        item=dict(**r,beats=t,speeds=speed,track=traces,arm=[float(diff.max()),float(now.max())],
               before=[j+1 for _,_,j in groupsBefore],after=[j+1 for _,_,j in groupsAfter],tipShiftMm=float(worstTip),
               slip=[max(q['actualMm'] for q in slip(z,f).values()) for z in (f,g)],originalMask=max(q['fixedMm'] for q in slip(g,f).values()),
               H=slides.get((stem,k)),lost=sum(i['lost'] for i in slip(g,f).values()))
        if r['focus']=='feet':
            assert item['slip'][1]<item['H'] and item['originalMask']<item['H'] and not item['lost']
            assert worstTip==0
        print(r['i'],k,np.round(item['arm'],2),item['after'],round(worstTip,3),flush=True)
        cases.append(item)
    table(ROOT_K/'frame-samples.csv',ledger)
    table(ROOT_K/'peaks.csv',events)
    dump(ROOT_K/'traces.json',cases)
    print(len(ledger),'native and half samples',len(events),'peak groups')
if __name__=='__main__':run()
