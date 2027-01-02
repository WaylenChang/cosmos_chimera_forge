"""Read both exports and test native tangents, midpoint contact and actual cuts."""
from common_i import *
from armed6 import grip_offset
def measure(w,x,e):
    p,q,o,m=dense(x)
    n=len(p);t=np.arange(n)*.5
    d=(p[:,1],q,o,m)
    events=contacts(w.parts,p,q,o,m)
    union=set().union(*events.values())
    dist=[]
    for i,(j,s) in enumerate(HANDS):
        if w.sword:
            local=mul(transpose(m),p[:,j]-o)
            diff=local+grip_offset(transpose(m)@q[:,j],s)-[0,(-.066 if j==14 else .042),0]
            if j==14 and e.get('support')=='flat':diff=local-[-.0585,.399,0]
            if j==14 and e.get('support')=='transfer':continue
            dist.append(norm(diff))
        else:
            origin=p[:,j]+off(q[:,j],s,w.radius)-o
            gap=norm(np.cross(m[:,:,1],origin))
            if i and 'guideOpen' in e:gap[np.interp(t,np.arange(size(x)),opening(e))>0]=0
            dist.append(gap)
    g=np.max(dist,axis=0)*1000
    f=footprint(p,q)
    wrist=[];elbow=[];arm=[]
    for j,s in HANDS:
        u=unit(p[:,j]-p[:,j-2])
        bend=p[:,j-1]-p[:,j-2];pole=unit(bend-dot(bend,u)[:,None]*u)
        carried=mul(aim(u[:-1],u[1:]),pole[:-1])
        swing=np.r_[0.,np.cumsum(np.arctan2(dot(u[1:],np.cross(carried,pole[1:])),dot(carried,pole[1:])))]
        elbow.append(np.rad2deg(np.max(abs(swing[40:]-swing[:-40]),initial=0)))
        loc=transpose(q[::2,j-1])@q[::2,j]
        wrist.append(np.degrees(norm(omega(loc)).max()/120))
        arm.append(norm(np.diff(p[::2,j-1],axis=0)).max()*1000)
    face=e['event'].get('face',1);tip=w.tip(x,face)
    v=np.diff(tip,axis=0)*120
    vel=norm(v);dv=norm(np.diff(v,axis=0))
    ang=omega(x[3])
    middle=vel[len(vel)//5:len(vel)*4//5]
    body=np.diff(points(x)[:,[1,4,6,13,14,36,37]],axis=0)*120
    j=norm(np.diff(body,axis=0))
    row=dict(samples=n,crossings=len(union),pairs={k:len(v) for k,v in events.items()},
        nativeGripMm=g[::2].max(),halfGripMm=g[1::2].max(),floorMm=w.floor(d).min()*1000,
        soleMm=min(i[3].min() for i in f)*1000,elbow=max(elbow),step=max(wrist),elbowStepMm=max(arm),
        velocity=vel.max(),minMiddle=middle.min(),quietMs=np.count_nonzero(middle<.15)/.12,
        angularStep=norm(np.diff(ang,axis=0)).max(),tipStep=dv.max(),tipAt=int(dv.argmax()+1),
        tipRms=np.mean(dv**2)**.5,bodyStep=j.max(),cost=quality(w,x),
        first=v[0].tolist(),last=v[-1].tolist(),startOmega=ang[0].tolist(),endOmega=ang[-1].tolist())
    limb=p[::2][:,[13,14,36,37]]
    acc=norm(np.diff(limb,axis=0,n=2))
    hip=norm(np.diff(p[::2,1],axis=0,n=2))
    row.update(armAccelMm=acc.max()*1e3,armJerkMm=norm(np.diff(limb,n=3,axis=0)).max()*1e3,
        armAt=int(np.unravel_index(acc.argmax(),acc.shape)[0]+1),hipAccelMm=hip.max()*1e3)
    if e['event']:
        tick=e['event']['tick'];r=slice(max(0,tick-36),tick+22)
        axis=x[3][:,:,1];tip=w.tip(x,face)
        row.update(angle=float(np.degrees(np.arccos((axis[r]@axis[tick]).clip(-1,1))).max()),
                   velocityAt=((tip[tick+1]-tip[tick-1])*60).tolist(),reachHip=float(tip[tick,2]-x[0][tick,2]))
        if not w.sword:
            g=grips(x,w)
            rear=x[2]+g[:,0,1,None]*axis-x[0]
            row.update(drawMm=np.ptp(rear[r]@axis[tick])*1000,buttMm=(g[r,0,1]-w.ends[0]).mean()*1000,
                       leadMm=np.ptp(g[r,1,1])*1000)
    return row,f
def audit(stem):
    w=config(stem);dest=path(stem,'I');orig=OUT/'B'/(w.name+'.glb')
    with urlopen('http://127.0.0.1:19831/B/'+dest.name,timeout=30) as req:
        assert hashlib.sha256(req.read()).hexdigest()==sha(dest)
    doc=load(dest);tags=doc['asset']['extras']
    assert tags['motionParent']==sha(orig) and tags['revision']==22 and tags['combinations']==w.links
    meta={a['name']:a['extras'] for a in doc['animations']}
    assert set(meta)==set(w.entries)
    prior=ROOT_I/'pilot1'/(stem+'.json')
    cache=json.loads(prior.read_bytes()) if prior.exists() else {}
    cache=cache.get('cases',{}) if cache.get('oldHash')==sha(orig) else {}
    data={};poses={};seams=[];velocities=[];baseline=[]
    for i,(k,e) in enumerate(meta.items()):
        x,old=read(w,k);y,_=read(w,k,True)
        for field in ('id','route','entry','start','end','attack','target'):
            assert old.get(field)==e.get(field),(k,field)
        if k in cache:
            before=cache[k]['before']
            f=footprint(*dense(x)[:2])
        else:before,f=measure(w,x,old)
        after,g=measure(w,y,e)
        def travel(a,b,mask='actualMm'):return max(v[mask] for v in slip(a,b).values())
        after['slip']=travel(g,g);before['slip']=travel(f,f)
        if before['samples']==after['samples']:after['fixedSlip']=travel(g,f,'fixedMm')
        data[k]=dict(before=before,after=after,route=e['route'],kind='combo' if e.get('combo') else 'stance' if e.get('transition') else 'public')
        if not e.get('transition'):
            poses[k]=y
            if e['event']:
                assert e['event']['tick']==old['event']['tick']
                assert norm(np.array(e['event']['trajectory'])-w.tip(y,e['event'].get('face',1))).max()<.00001
        if e.get('combo'):
            a,b=e['attack'],e['target'];s,t=e['depart'],e['resume']
            assert s>=max(meta[a].get('beats') or [meta[a]['event']['tick']])+1
            assert t<min(meta[b].get('beats') or [meta[b]['event']['tick']])
            l=poses[a];r=poses[b]
            seams.extend([(gap(part(y,slice(0,2)),part(l,slice(s,s+2)),0),k,'exit'),
                      (gap(part(y,slice(-2,None)),part(r,slice(t-1,t+1)),e['delta']),k,'entry')])
            def join_speed(first,mid,last,a,b):
                v1=np.diff(w.tip(first),axis=0)*120
                v2=np.diff(w.tip(mid),axis=0)*120
                v3=np.diff(w.tip(last),axis=0)*120
                return [norm(v2[0]-v1[a-1]),norm(v3[b]-v2[-1])]
            new=join_speed(l,y,r,s,t)
            prev=join_speed(read(w,a)[0],x,read(w,b)[0],old['depart'],old['resume'])
            velocities.extend(new);baseline.extend(prev)
            data[k].update(oldEdge=prev,newEdge=new,depart=s,resume=t)
        if i%45==0:print(stem,'readback',i,len(meta),flush=True)
    ports={}
    for k,y in poses.items():
        e=meta[k]
        for tick,port in [(0,'start'),(-1,'end')]:
            base=part(move(y,-y[0][tick]*Z),tick)
            ref=ports.setdefault(e[port],base)
            seams.append((gap(base,ref,0),k,port))
        if e.get('entry'):
            id,off,stop=e['entry'];n=stop*4+1
            reference=part(read(w,k)[0],slice(0,n)) if w.sword else part(poses[w.byid[id]],slice(off*4,off*4+n))
            seams.append((gap(part(y,slice(0,n)),reference,0),k,'R10 entry' if w.sword else 'prefix'))
    for k,e in meta.items():
        if e.get('transition') and not e.get('combo'):
            y,_=read(w,k,True)
            for tick,port in [(0,'start'),(-1,'end')]:
                seams.append((gap(part(move(y,-y[0][tick]*Z),tick),ports[e[port]],0),k,port))
    whole=w.roles[WH]
    for r,a,b in meta[whole]['phases']:
        piece=poses[w.roles[r]];section=part(poses[whole],slice(a,b+1))
        seams.append((gap(section,piece,section[0][0]-piece[0][0]),r,'phase'))
    phases={}
    for version in ('before','after'):
        results=[]
        for a,b in [(START,LOOP),(LOOP,LOOP),(LOOP,FINISH),(START,FINISH)]:
            left,right=(data[w.roles[r]][version] for r in (a,b))
            results.append([norm(np.array(left['last'])-right['first']),norm(np.array(left['endOmega'])-right['startOmega']),norm(np.array(left['last'])),norm(np.array(right['first']))])
        phases[version]=results
    worst=max(seams)
    result=dict(stem=stem,parent=w.name,hash=sha(dest),oldHash=sha(orig),cases=data,seam=worst,phase=phases,edge=[np.mean(baseline),np.mean(velocities)],
        public=len(poses),orders=sum('tick' in c['event'] for c in meta.values())**2)
    dump(ROOT_I/(stem+'.json'),result)
    print(stem,worst,phases['after'],flush=True)
    assert worst[0]<.00001,worst
if __name__=='__main__':audit(sys.argv[1])
