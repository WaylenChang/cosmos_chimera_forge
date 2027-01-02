"""Per-hand attack and per-transition mass and momentum checks on packed floats."""
from audit_ac import *
from balance import barycenter


sys.path.insert(0,str(Path(__file__).resolve().parent))
from report import csvout
def measure(x,keys,density=1):
    # Half-time local SLERP and FK. Keep the full history for threshold review.
    z=x.astype(float)
    h=dense(z[:,:3])
    q=world(matrix(dense(signfix(z[:,3:215].reshape(-1,N,4)))))
    p=fk(q,h);items={};tips={}
    for i,k in enumerate(keys):
        v=z[:,215+i*10:225+i*10]
        v=np.column_stack([dense(v[:,:3]),unitq(dense(signfix(v[:,3:7]))),dense(v[:,7:])])
        items[k]=v
        tips[k]=v[:,:3]+(.18*matrix(v[:,3:7])[:,:,2] if 'shield' in k else length(k)*matrix(v[:,3:7])[:,:,1])
    mass=barycenter(p,items)
    ticks=2*density
    native=mass[::ticks]
    jerk=norm(np.diff(native,n=3,axis=0))*1000
    return dict(peak=jerk.max(),rms=np.sqrt(np.mean(jerk**2)),speed=norm(np.diff(native,axis=0)).max()*120),mass,tips,p,q
def metric(tip,tick):
    v=np.diff(tip[::2],axis=0)*120
    return dict(arc=norm(np.diff(tip,axis=0)).sum(),span=norm(np.ptp(tip,axis=0)),peak=norm(v).max(),
        contact=norm(v[tick-1]),reach=tip[tick*2,2])

def ledger():
    actions=[];mass=[];grips=[];wheel=[];shields=[]
    for s in STEMS:
        capture(s)
        old,_,_,_=tracks(s,'AB')
        rows,edges,keys,meta=tracks(s,'AC')
        for key,(x,c) in [*rows.items(),*edges.items()]:
            edge=key in edges
            rate=c.get('density',1)
            m,center,tips,p,q=measure(x,keys,rate)
            mass.append(dict(stem=s,slot=key,edge=edge,**m))
            if s in STEMS[:2]:
                for i,k in enumerate(keys):
                    sign=side(k);j=14 if sign==1 else 37
                    # Unwrap the actual mounted blade in the palm frame.
                    z=x[:,215+10*i:225+10*i].astype(float)
                    rel=transpose(q[:,j])@matrix(dense(signfix(z[:,3:7])))
                    alpha=np.unwrap(np.arctan2(sign*rel[:,0,1],rel[:,2,1]))
                    sweep=np.abs(np.degrees(np.diff(alpha[::2])))
                    assert np.degrees(np.ptp(alpha))<181 if c.get('swaps') else np.degrees(np.ptp(alpha))<1
                    if not c.get('swaps'):
                        assert sweep.sum()<.1,(key,sweep.sum())
                    else:
                        assert abs(sweep.sum()-180)<.1,(key,sweep.sum())
                        a,b=np.where(sweep>.01)[0][[0,-1]]
                        wrist=norm(np.diff(p[::2,j],axis=0))
                        peak=sweep.argmax()
                        grips.append(dict(stem=s,edge=key,hand=k,start=a/rate,stop=(b+1)/rate,
                                          peak=peak/rate,degrees=sweep.sum(),ms=(b+1-a)*1000/(120*rate),
                                          leadMM=wrist[:a].sum()*1000,duringMM=wrist[a:b+1].sum()*1000,
                                          afterMM=wrist[b+1:].sum()*1000,peakDPS=sweep.max()*120*rate))
            if 'flurry' in key:
                for j in [14,37]:
                    rel=transpose(q[:,j-1])@q[:,j]
                    inc=np.degrees(R.from_matrix(rel[1:]@transpose(rel[:-1])).as_rotvec())
                    wheel.append(dict(stem=s,slot=key,edge=edge,hand=BONES[j],bend=bend(q,j).max(),step=norm(inc).max()*2*rate,axial=np.ptp(np.r_[0,inc[:,0].cumsum()])))
            if edge:continue
            if key in old and c['event'].get('surface')!='shield':
                y,b=old[key]
                assert b['id']==c['id'] and b['frames']==c['frames'] and b['event'].get('tick')==c['event'].get('tick')
                if c['event']:
                    _,_,previous,_,_=measure(y,keys)
                    for k in keys:
                        if 'shield' in k:continue
                        e=c['event'];tick=e['accents'].get(k,e['tick'])
                        a=metric(tips[k],tick);z=metric(previous[k],tick)
                        actions.append(dict(stem=s,slot=key,weapon=k,active=k==e['key'] or k in e['accents'],
                           **{field:a[field]/max(1e-9,z[field]) for field in ('arc','span','peak','contact')},reach=a['reach'],oldReach=z['reach']))
            elif c['event']:
                k=c['event']['key'];assert 'shield' in k
                i=keys.index(k)
                facing=matrix(x[:,218+10*i:222+10*i])[:,2,2]
                shields.append(dict(stem=s,slot=key,facing=facing.min(),travel=c['travel'],**metric(tips[k],c['event']['tick'])))
    for filename,data in zip(('amplitude','balance','grips','wheel','shields'),(actions,mass,grips,wheel,shields)):
        csvout(filename+'.csv',data)
    for label,arr,fields in [('active',[r for r in actions if r['active']],['arc','span','peak','contact']),('grips',grips,['ms','duringMM','leadMM','afterMM','peakDPS']),('wheel',[r for r in wheel if not r['edge']],['bend','step','axial'])]:
        print(label,len(arr))
        for field in fields:
            print(field,np.percentile([r[field] for r in arr],[0,50,100]))
if __name__=='__main__':ledger()
