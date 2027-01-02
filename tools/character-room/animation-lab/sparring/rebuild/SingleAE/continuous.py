"""Measure signed winding on reopened local keys and quaternion midpoints."""
from audit_ae import *
from report import csvout
from balance import barycenter
def angle(v,air):
    return np.degrees(np.unwrap(np.arctan2(v[:,2],v[:,1]) if air else np.arctan2(v[:,0],v[:,2])))
def queued():
    capture('dual')
    clips,edges,keys,meta=tracks('dual','AE')
    route=['atk_flurry_'+k for k in ('start','loop','loop','finish')]
    chunks=[];at=68
    for a,b in zip(route,route[1:]):
        x,c=edges[meta['combinations'][a][b]]
        assert c['density']==1
        chunks.extend([clips[a][0][at:c['depart']],x[:-1]])
        at=c['resume']
    chunks.append(clips[route[-1]][0][at:15])
    z=np.vstack(chunks).astype(float)
    assert len(z)==207
    trace=[]
    for k,col in zip(keys,(218,228)):
        v=matrix(dense(signfix(z[:,col:col+4])))[:,:,1]
        phi=angle(v,True);phi-=phi[0]
        d=np.diff(phi)*240
        assert d.min()>300 and abs(phi[384]-1080)<.01
        for i,value in enumerate(d):
            trace.append(dict(tool=k,tick=68+i/2,unwrappedDeg=phi[i],angularDPS=value))
        print(k,phi[384],d.min())
    csvout('queued-roll.csv',trace)

def measure():
    queued()
    result=[];posture=[];cuts=[];traces=[]
    for s in STEMS:
        capture(s)
        for b in ('AD','AE'):
            clips,edges,keys,meta=tracks(s,b)
            for slot,(x,c) in sorted(clips.items(),reverse=True):
                air=slot.startswith('atk_flurry_')
                if not air and 'spin' not in slot:continue
                x=x.astype(float)
                h=dense(x[:,:3]);q=world(matrix(dense(signfix(x[:,3:215].reshape(-1,N,4)))))
                p=fk(q,h)
                tools={}
                for k,i in zip(keys,range(215,x.shape[1],10)):
                    tools[k]=np.c_[dense(x[:,i:i+3]),unitq(dense(signfix(x[:,i+3:i+7]))),dense(x[:,i+7:i+10])]
                soles=[shoes(p,q,j)[0] for j in (9,32)]
                a=c['event']['tick'];o=h
                if air:
                    o=barycenter(p,tools)
                    if slot.endswith('start'):
                        low=h[:80,1].argmin()
                        release=np.where(np.minimum(*soles)[:128]<.012)[0][-1]
                        level=np.where(q[:,4,0,1]>np.cos(np.deg2rad(18)))[0][0]
                        posture.append(dict(bank=b,lowKey=low/2,compression=h[0,1]-h[low,1],
                            liftKey=release/2,bankAtLift=np.degrees(np.arcsin(q[release,4,0,1].clip(-1,1))),
                            horizontalKey=level/2,rise=h[level,1]-h[low,1],
                            forwardBeforeLift=np.ptp(h[:release+1,2]),freeKnee=p[release,8,1]-p[release,31,1]))
                        i,j=136,264
                    elif slot.endswith('finish'):
                        touchdown=np.where(np.minimum(*soles)<.012)[0][0]
                        posture[-1].update(landing=touchdown/2,kneeY=p[:,8,1].min(),lowHip=h[:,1].min(),
                            standHip=h[-1,1],hit=a,bladeY=np.asarray(c['event']['trajectory'])[:,1].min())
                        i,j=0,28
                    else:i,j=0,128
                else:
                    i,j=2*(a-20),2*(a+48)
                    if b=='AE':
                        for e,(_,r) in edges.items():
                            if r['mode']!='queue':continue
                            if r['first']==slot:assert r['depart']>=j//2
                            if r['last']==slot:assert r['resume']<=i//2
                def check(part,v):
                    u=angle(v,air)
                    l,m=i,j
                    d=np.diff(u[l:m+1])*240
                    result.append(dict(bank=b,stem=s,slot=slot,part=part,start=l/2,end=m/2,
                        travel=u[m]-u[l],slowestDPS=d.min(initial=1e6),fastestDPS=d.max(initial=-1e6)))
                check('chest',q[:,4,:,2])
                if not air:check('pelvis',q[:,1,:,2])
                for k,v in tools.items():
                    if 'shield' in k:continue
                    blade=matrix(v[:,3:7])[:,:,1]
                    tip=v[:,:3]+length(k)*blade
                    check(k+' axis',blade)
                    check(k+' tip',tip-o)
                    if air:continue
                    seg=slice(i,j+1)
                    tau,alpha,beta=[angle(y[seg],False) for y in (tip-h,blade,v[:,:3]-h)]
                    vel=norm(np.diff(tip[seg],axis=0))*240
                    tag=dict(stem=s,bank=b,slot=slot,tool=k)
                    # Hold one fixed center for the whole orbit as a second
                    # measurement independent of the travel of the pelvis.
                    path=tip[seg]
                    origin=.5*(np.max(path,axis=0)+np.min(path,axis=0))
                    theta=angle(path-origin,False)
                    cuts.append(dict(**tag,fixedTravel=theta[-1]-theta[0],fixedMinDPS=np.diff(theta).min()*240,first=i/2,last=j/2,hit=a,tipTravel=tau[-1]-tau[0],
                        axisTravel=alpha[-1]-alpha[0],hiltTravel=beta[-1]-beta[0],
                        tipMinDPS=np.diff(tau).min()*240,axisMinDPS=np.diff(alpha).min()*240,hiltMinDPS=np.diff(beta).min()*240,
                        tipHeightMM=np.ptp(tip[seg,1])*1000,maxPitch=np.degrees(np.arcsin(abs(blade[seg,1]).max())),
                        arcM=vel.sum()/240,peakMPS=vel.max(),hitMPS=vel[39],minRadius=norm((tip-h)[seg]*[1,0,1]).min()))
                    for t in range(j-i+1):
                        traces.append(dict(**tag,key=(i+t)/2,tipDeg=tau[t]-tau[0],bladeDeg=alpha[t]-alpha[0],gripDeg=beta[t]-beta[0],
                            x=tip[i+t,0],y=tip[i+t,1],z=tip[i+t,2],pitch=np.degrees(np.arcsin(blade[i+t,1]))))
    csvout('level.csv',cuts);csvout('horizontal.csv',traces)
    csvout('winding.csv',result);csvout('jump.csv',posture)
    print(posture)
    for r in result:
        if r['bank']=='AE':
            print(r['stem'],r['slot'],r['part'][-9:],round(r['travel'],2),round(r['slowestDPS'],2))
if __name__=='__main__':measure()
