"""Reopen O and G. Retain the baseline shoe masks as well as the measured support."""
from action import *
from poles_e_check import geometry,movement,sample
def verify(stem,revision='G'):
    draft,baseline='O','F'
    prior_path=WORKP/baseline
    output=WORKP/revision
    w,parts=setup(stem)
    prev=json.loads((prior_path/(stem+'-audit.json')).read_bytes())
    hashes={**prev['hashes'],draft:sha(path(stem,draft)),revision:sha(path(stem,revision))}
    for stage,digest in hashes.items():
        assert sha(path(stem,stage))==digest
        with urlopen('http://127.0.0.1:19831/B/'+path(stem,stage).name,timeout=25) as response:
            assert hashlib.sha256(response.read()).hexdigest()==digest
    prototype=geometry(w,draft)
    a=geometry(w,revision);parent=load(path(stem,'D'))
    root=a['asset']['extras']
    assert root['revision']==REV[revision] and root['stage']==revision and root['motionParent']==hashes[draft]
    assert root['clockContract']==hashes['D']
    for field in ('transitions','combinations'):
        assert root[field]==parent['asset']['extras'][field]
    meta={a['name']:a['extras'] for a in a['animations']}
    old={a['name']:a['extras'] for a in parent['animations']}
    assert set(meta)==set(old)
    public={};poses={};links={};gaps=[];seams=[];proto={}
    sources={}
    for i,(k,entry) in enumerate(meta.items()):
        route=entry['route'];link=entry['transition']
        for field in ('id','route','entry','depart','resume','frames','duration','start','end'):
            assert entry.get(field)==old[k].get(field),(k,field)
        row,x,e=sample(w,parts,revision,k)
        def dense(stage):
            t,p,q,it,info=get('B',named(w.stem,stage),k)
            return sample_glb(t,p,q,{key:it[w.key]},info,True)
        t,p,q,o,m,_=dense(revision)
        _,pb,qb,_,_,_=dense(baseline)
        row['shoes']=slip(footprint(p,q),footprint(pb,qb))
        row['bend']=[]
        for j,s in HANDS:
            axis=unit(p[:,j]-p[:,j-2])
            bend=project(p[:,j-1]-p[:,j-2],axis)
            priorB=mul(aim(axis[:-1],axis[1:]),bend[:-1])
            phi=np.r_[0.,np.cumsum(np.arctan2(dot(axis[1:],np.cross(priorB,bend[1:])),dot(priorB,bend[1:])))]
            swing=np.rad2deg(abs(phi[40:]-phi[:-40]))
            loc=transpose(q[:,j-1])@q[:,j]
            step=np.rad2deg(R.from_matrix(loc[1:]@transpose(loc[:-1])).magnitude())
            row['bend'].append(dict(swivelDeg=float(swing.max(initial=0)),maxHalfStep=float(step.max()),at=float(step.argmax()/2)))
        if not link:
            row['fromFdeg']=float(np.mean(np.rad2deg(R.from_matrix((q[:,1:15]@transpose(qb[:,1:15])).reshape(-1,3,3)).magnitude())**2)**.5)
            row['beats']=entry.get('beats',[])
            row['yawRangeDeg']=float(np.ptp(np.rad2deg(np.unwrap(np.arctan2(q[:,4,0,2],q[:,4,2,2])))))
            row['pitchRangeDeg']=float(np.ptp(np.rad2deg(np.arcsin(m[:,1,1].clip(-1,1)))))
            if entry.get('phases'):
                for sub,first,last in entry['phases']:
                    subx,_=read_stage(w,revision,w.slot(sub))
                    assert gap(part(x,slice(first,last+1)),subx,0)<1e-5
        prior=prev['transitions'][k] if link else prev['public'][route]
        row['priorCrossings']=prior['crossingSamples']
        row['priorSlipMm']=max(f['actualMm'] for f in prior['shoes'].values())
        row['priorGripMm']=prior['midGripMm']
        row['priorWristDeg']=prior['wristDeg']
        if not link:
            proto[route],a,pm=sample(w,parts,draft,k)
            base,_=read_stage(w,'D',k)
            joints=[1,2,3,4,7,8,9,30,31,32]
            parents=[0,1,2,3,1,7,8,1,30,31]
            def relative(v):
                return transpose(v[1][:,parents])@v[1][:,joints]
            d=relative(x)@transpose(relative(base))
            angle=np.rad2deg(R.from_matrix(d.reshape(-1,3,3)).magnitude())
            row['bodyRmsDegFromD']=float(np.mean(angle**2)**.5)
            assert row['bodyRmsDegFromD']>.01,(k,'old body')
            assert e['motion']==pm['motion']
            src=e['motion']['tracks']
            for track in src:
                if 'entry' in track:continue
                assert (decode(track['key']) if track['key'] in AD else tracks(track['key']))[2]['sha256']==track['sha256']
                assert len(track['clock'])==size(x)
            video=e['motion']['video']
            if video:
                assert observation(video.get('interval',video['clip']))[1]['sha256']==video['sha256']
            sources[route]=dict(id=e['id'],tracks=[{j:v for j,v in take.items() if j not in ('clock','weight','nodes')} for take in src],
                 video=({j:v for j,v in video.items() if j not in ('clock','weight')} if video else None),cue=e.get('videoCue'))
        face=entry['event'].get('face',1)
        if entry['event']:
            tick=entry['event']['tick']
            assert tick==old[k]['event']['tick']
            assert norm(w.tip(x,face)-np.asarray(entry['event']['trajectory'])).max()<.00001
            def measure(v):
                st=grips(v,w)[:,:,1];tip=w.tip(v,face)-v[0]
                return dict(hipZ=float(tip[tick,2]),maxHipZ=float(tip[:,2].max()),
                    pullCm=float((tip[tick,2]-tip[min(tick+18,len(tip)-1),2])*100),
                    buttCm=float((st[tick,0]-w.ends[0])*100),spanCm=float((st[tick,1]-st[tick,0])*100),
                    prepSpanCm=float((st[tick-23,1]-st[tick-23,0])*100))
            if revision=='G':
                base,_=read_stage(w,baseline,k)
                st=grips(x,w)[:,:,1]
                row['rearCmRange']=(100*np.array([min(st[:,0]),max(st[:,0])])-100*w.ends[0]).tolist()
                row['guideStrokeCm']=float(100*np.ptp(st[:,1]-st[:,0]))
            row.update(parentHit=measure(base),newHit=measure(x),method=e['method'],reference=e['videoCue'])
        if link:
            links[k]=row
            if e.get('combo'):
                src=poses[e['attack']];dst=poses[e['target']]
                j=e['depart'];z=e['resume']
                assert j>meta[e['attack']]['event']['tick'] and z<meta[e['target']]['event']['tick']
                error=max(gap(part(x,slice(0,2)),part(src,slice(j,j+2)),0),
                          gap(part(x,slice(-2,None)),part(dst,slice(z-1,z+1)),e['delta']))
            else:
                src=poses[w.slot(PORTS[e['start']])];dst=poses[w.slot(PORTS[e['end']])]
                error=max(gap(part(x,0),part(src,0),0),gap(part(x,-1),part(dst,0),e['delta']))
            seams.append((error,k,'join'))
        else:
            public[route]=row;poses[k]=x
        if i%32==0:print(stem,'reopened',i,'of',len(meta),flush=True)
    for k,x in poses.items():
        e=meta[k]
        for port,tick in [(e['start'],0),(e['end'],-1)]:
            base=poses[w.slot(PORTS[port])]
            seams.append((gap(part(x,tick),part(base,0),(x[0][tick]-base[0][0])*Z),k,port))
        if 'entry' in e:
            id,offset,length=e['entry'];n=length*4+1
            ref=poses[next(key for key,c in meta.items() if c['id']==id)]
            gaps.append((gap(part(x,slice(0,n)),part(ref,slice(offset*4,offset*4+n)),0),k))
    assert max(seams)[0]<.00001 and max(gaps)[0]<.00001,(max(seams),max(gaps))
    assert len(prototype['animations'])==len(public)
    dump(output/(stem+'-audit.json'),dict(stem=stem,hashes=hashes,public=public,transitions=links,
        prototype=proto,sources=sources,worstSeam=max(seams),prefixErrors=gaps,orders=len(w.attacks)**2))
    print(stem,'audited',len(public),len(links),max(seams),flush=True)

