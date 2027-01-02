"""Per-hand attack and per-transition mass and momentum checks on packed floats."""
from audit_y import *
from balance import barycenter
from audit_x import tracks as baseline
sys.path.insert(0,str(YDIR))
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
        tips[k]=v[:,:3]+length(k)*matrix(v[:,3:7])[:,:,1]
    mass=barycenter(p,items)
    ticks=2*density
    native=mass[::ticks]
    jerk=norm(np.diff(native,n=3,axis=0))*1000
    return dict(peak=jerk.max(),rms=np.sqrt(np.mean(jerk**2)),speed=norm(np.diff(native,axis=0)).max()*120),mass,tips,p,q
def metric(tip,tick):
    v=np.diff(tip[::2],axis=0)*120
    return dict(arc=norm(np.diff(tip,axis=0)).sum(),span=norm(np.ptp(tip,axis=0)),peak=norm(v).max(),
        contact=norm(v[tick-1]),reach=tip[tick*2,2])
def run():
    actions=[];bridges=[];arms=[]
    for s in STEMS:
        capture(s)
        old,oe,keys,_=baseline(s,'X')
        new,ne,other,_=tracks(s,'Y')
        assert keys==other and old.keys()==new.keys() and oe.keys()==ne.keys()
        arrays={}
        for first,last,edge in [(old,new,False),(oe,ne,True)]:
            for id,(v,c) in last.items():
                u,b=first[id]
                assert u.shape==v.shape and b['frames']==c['frames']
                if edge:assert (b['depart'],b['resume'])==(c['depart'],c['resume'])
                else:assert b['id']==c['id'] and b['event'].get('tick')==c['event'].get('tick')
                period=c.get('density',1)
                m0,a0,t0,p0,q0=measure(u,keys,period)
                m1,a1,t1,p1,q1=measure(v,keys,period)
                arrays[id]=np.column_stack([a0,a1]).astype('<f4')
                row=dict(stem=s,slot=id,edge=edge,deltaMM=1000*norm(a1-a0).max(),hipMM=1000*norm(p1[:,1]-p0[:,1]).max())
                for tag,m in [('X',m0),('Y',m1)]:row.update({tag+'_'+k:w for k,w in m.items()})
                bridges.append(row)
                if s=='dual' and 'flurry' in id:
                    for j in (14,37):
                        r=dict(stem=s,slot=id,edge=edge,hand=BONES[j])
                        for tag,q in [('X',q0),('Y',q1)]:
                            swing=bend(q,j)
                            rel=transpose(q[:,j-1])@q[:,j]
                            inc=np.degrees(R.from_matrix(rel[1:]@transpose(rel[:-1])).as_rotvec())
                            r.update({tag+'_bend':swing.max(),tag+'_at':swing.argmax()/(period*2),
                                      tag+'_step':norm(inc).max()*(period*2),tag+'_axial':np.ptp(np.r_[0,inc[:,0].cumsum()])})
                        arms.append(r)
                if edge or not c['event']:continue
                for k in keys:
                    if 'shield' in k:continue
                    e=c['event'];a=e['accents'].get(k,e['tick'])
                    r=dict(stem=s,slot=id,weapon=k,tick=a,active=k==e['key'] or k in e['accents'])
                    for tag,t in [('X',t0[k]),('Y',t1[k])]:
                        r.update({tag+'_'+name:w for name,w in metric(t,a).items()})
                    for name in ['arc','span','peak','contact']:r[name]=r['Y_'+name]/max(1.e-9,r['X_'+name])
                    r['pathDiffMM']=norm(t1[k][::2]-t0[k][::2]).max()*1000
                    if k in e['accents'] and dagger(k):
                        for tag,t,x in [('X',t0[k],u),('Y',t1[k],v)]:
                            index=215+10*keys.index(k)
                            n=matrix(x[a,index+3:index+7])[:,1]
                            r[tag+'_pull']=dot(t[2*(a+5)]-t[2*(a+16)],n)
                            r[tag+'_drive']=dot(t[2*a]-t[2*(a-14)],n)
                    actions.append(r)
        np.savez_compressed(Y/(s+'-mass.npz'),**arrays)
    csvout('amplitude.csv',actions);csvout('balance.csv',bridges);csvout('wheel.csv',arms)
    for k in ['arc','span','peak','contact']:
        print(k,min((r[k],r['stem'],r['slot']) for r in actions))
    for k in ['pull','drive']:
        x=np.array([r['Y_'+k]-r['X_'+k] for r in actions if 'X_'+k in r])
        print(k,len(x),sum(x>1.e-4),np.round(np.percentile(x,[0,50,100])*1000,2))
    for edge in [False,True]:
        z=[r for r in bridges if r['edge']==edge]
        print('edge',edge,len(z),'changed',sum(r['deltaMM']>.01 for r in z),'mass jerk rms',*[np.mean([r[tag+'_rms'] for r in z]) for tag in 'XY'])
        print('wheel max',*[max((r[tag+'_bend'],r['slot']) for r in arms if r['edge']==edge) for tag in 'XY'])
if __name__=='__main__':run()
