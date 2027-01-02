"""Validate the exact C GLBs against the B parents and the active lab."""
from poles_c import *

def geometry(w):
    doc,b,offset=filedata('B',named(w.stem,'C'))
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

def verify(stem):
    w,parts=setup(stem)
    prev=json.loads((WORKP/(stem+'-audit.json')).read_bytes())
    hashes=dict(prev['hashes'],C=sha(path(stem,'C')))
    for stage,digest in hashes.items():
        assert sha(path(stem,stage))==digest
        with urlopen('http://127.0.0.1:19831/B/'+path(stem,stage).name,timeout=25) as response:
            assert hashlib.sha256(response.read()).hexdigest()==digest
    a=geometry(w)
    parent=load(path(stem,'B'))
    root=a['asset']['extras']
    assert root['revision']==13 and root['stage']=='C' and root['motionParent']==hashes['B']
    for item in ('transitions','combinations','physics','control','pins'):
        assert root[item]==parent['asset']['extras'][item]
    meta={a['name']:a['extras'] for a in a['animations']}
    old={a['name']:a['extras'] for a in parent['animations']}
    assert set(meta)==set(old)
    public={};poses={};links={};gaps=[];seams=[]
    changed=json.loads((CROOT/(stem+'-edits.json')).read_bytes())
    for i,(k,entry) in enumerate(meta.items()):
        route=entry['route'];link=entry['transition']
        for field in ('id','route','entry','delta','depart','resume','frames','duration','start','end'):
            assert entry.get(field)==old[k].get(field),(k,field)
        row,_,x,e=screen(w,parts,'C',k)
        prior=prev['transitions'][k] if link else prev['public'][route]['B']
        assert row['nativeGripMm']<.01,(k,row['nativeGripMm'])
        assert row['crossingSamples']<=prior['crossingSamples'],(k,row['crossingSamples'],prior['crossingSamples'])
        if k in changed or not link:
            base,_=read_stage(w,'B',k)
            face=entry['event'].get('face',1)
            row['before']=movement(base,w,face)
            row['after']=movement(x,w,face)
            assert row['after']['minSpanM']>.10
            if entry['event']:
                tick=entry['event']['tick']
                assert tick==old[k]['event']['tick']
                assert gap(part(x,slice(tick-1,tick+2)),part(base,slice(tick-1,tick+2)),0)<.00001
                assert norm(w.tip(x,face)-np.asarray(entry['event']['trajectory'])).max()<.00001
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
    dump(CROOT/(stem+'-audit.json'),dict(stem=stem,hashes=hashes,public=public,transitions=links,
        worstSeam=max(seams),prefixErrors=gaps,orders=len(w.attacks)**2,accepted=len(changed)))
    print(stem,'audited',len(public),len(links),max(seams),flush=True)

