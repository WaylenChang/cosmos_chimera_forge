"""Validate the exact D GLBs against the C parents and the active lab."""
from poles_c import *
from poles_d import DR

def geometry(w):
    doc,b,offset=filedata('B',named(w.stem,'D'))
    def arr(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        dtype={5126:'<f4',5123:'<u2'}[a['componentType']]
        return np.frombuffer(b,dtype,offset=offset+v['byteOffset'],count=v['byteLength']//np.dtype(dtype).itemsize)
    body,tool=[m['primitives'][0] for m in doc['meshes']]
    for field in ('POSITION','JOINTS_0','WEIGHTS_0'):assert np.allclose(arr(body['attributes'][field]),BODY[field].ravel())
    assert np.array_equal(arr(body['indices']),INDEX.ravel())
    assert np.array_equal(arr(tool['attributes']['POSITION']),w.vertices.ravel())
    assert np.array_equal(arr(tool['indices']),np.frombuffer(base64.b64decode(PROPS[w.key]['index']),'<u4'))
    assert np.allclose(arr(doc['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1),np.linalg.inv(BIND))
    return doc

def movement(x,w,face):
    p=points(x);h,q,o,m=x
    tip=w.tip(x,face)
    g=grips(x,w)[:,:,1]
    out=dict(tipArcM=float(norm(np.diff(tip,axis=0)).sum()),minStationM=float(g.min()),
             maxStationM=float(g.max()),minSpanM=float((g[:,1]-g[:,0]).min()),native=motion_cost(x).tolist())
    for j,s in HANDS:
        loc=transpose(q[:,j-1])@q[:,j]
        palm=mul(transpose(m),q[:,j,:,0])
        twist=np.unwrap(np.arctan2(palm[:,2],palm[:,0]))
        out['left' if s==1 else 'right']=dict(
            peakPalmRollDeg=np.rad2deg(abs(np.diff(twist))).max(),
            localStepDeg=np.rad2deg(R.from_matrix(loc[1:]@transpose(loc[:-1])).magnitude()).max(),
            elbowStepMm=norm(np.diff(p[:,j-1],axis=0)).max()*1000)
    return out

def audit_d(stem):
    w,parts=setup(stem)
    prev=json.loads((CROOT/(stem+'-audit.json')).read_bytes())
    hashes=dict(prev['hashes'],D=sha(path(stem,'D')))
    for stage,digest in hashes.items():
        assert sha(path(stem,stage))==digest
        with urlopen('http://127.0.0.1:19831/B/'+path(stem,stage).name,timeout=25) as response:
            assert hashlib.sha256(response.read()).hexdigest()==digest
    a=geometry(w)
    parent=load(path(stem,'C'))
    root=a['asset']['extras']
    assert root['revision']==14 and root['stage']=='D' and root['motionParent']==hashes['C']
    for item in ('transitions','combinations','physics','control','pins'):
        assert root[item]==parent['asset']['extras'][item]
    meta={a['name']:a['extras'] for a in a['animations']}
    old={a['name']:a['extras'] for a in parent['animations']}
    assert set(meta)==set(old)
    public={};poses={};links={};gaps=[];seams=[]
    changed=[]
    for i,(k,entry) in enumerate(meta.items()):
        route=entry['route'];link=entry['transition']
        for field in ('id','route','entry','delta','depart','resume','frames','duration','start','end'):
            assert entry.get(field)==old[k].get(field),(k,field)
        row,_,x,e=screen(w,parts,'D',k)
        prior=prev['transitions'][k] if link else prev['public'][route]
        base,_=read_stage(w,'C',k)
        assert max(abs(base[0]-x[0]).max(),abs(base[1][:,[1,7,8,9,10,30,31,32,33]]-x[1][:,[1,7,8,9,10,30,31,32,33]]).max())<1e-5
        row['priorCrossings']=prior['crossingSamples']
        row['soleChangeMm']=max(abs(row['shoes'][side]['actualMm']-prior['shoes'][side]['actualMm']) for side in ['left','right'])
        if gap(x,base,0)>.00001:changed.append(k)
        if 'guideOpen' in e:
            times,p,q,it,_=get('B',named(stem,'D'),k)
            t,p,q,o,m,_=sample_glb(times,p,q,{key:it[w.key]},e,True)
            g=grips((p[:,1],q,o,m),w)
            errors=norm(g[:,:,[0,2]])*1000
            opening=np.interp(np.arange(len(t))*.5,np.arange(len(times)),e['guideOpen'])
            row['release']=dict(peakMm=float(errors[:,1].max()),samples=int((opening>0).sum()),
                clearMm=float(errors[opening>.95,1].min()) if opening.max()>.95 else None,peak=float(opening.max()))
            errors[opening>0,1]=0
            row.update(nativeGripMm=float(errors[::2].max()),midGripMm=float(errors[1::2].max()),worstGripTick=float(errors.max(1).argmax()/2))
        assert row['nativeGripMm']<.01,(k,row['nativeGripMm'])
        face=entry['event'].get('face',1)
        row['before']=movement(base,w,face)
        row['after']=movement(x,w,face)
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
    dump(DR/(stem+'-audit.json'),dict(stem=stem,hashes=hashes,public=public,transitions=links,
        worstSeam=max(seams),prefixErrors=gaps,orders=len(w.attacks)**2,changed=changed))
    print(stem,'audited',len(public),len(links),max(seams),flush=True)

