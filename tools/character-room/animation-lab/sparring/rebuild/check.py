"""Release gate for this local prototype. No authority over user marks or adopted models."""
from mount import *
from readback import get,evidence
import seal
def signature(p):
    # Pelvis-relative wrists, elbows, knees and ankles on the same normalized clock.
    coords=(p[:,[8,9,13,14,31,32,36,37]]-p[:,1:2]).reshape(len(p),-1)
    return np.stack([np.interp(np.linspace(0,1,61),np.linspace(0,1,len(p)),v) for v in coords.T],1)
def check(version):
    seal.verify()
    play=json.loads((OUT/(version+'-play.json')).read_bytes())
    folder=OUT/version;manifest=json.loads((folder/'manifest.json').read_bytes())
    assert play['files']==[r['sha256'] for r in manifest['rows']]
    assert len(play['checks'])==len(actors) and set(play['live'])==set(ids)
    result=[]
    for i,(actor,row) in enumerate(zip(actors,manifest['rows'],strict=True)):
        stem=actor['stem'];file=folder/(stem+'.glb')
        assert row['sha256']==sha(file) and set(row['clips'])==set(ids)
        old=json.loads(gzip.decompress((LEGACY/(stem+'.json.gz')).read_bytes()))
        for role in ids:
            t,p,q,it,m=get(version,stem,role)
            assert np.isfinite(p).all() and np.isfinite(q).all()
            assert m['donors']==schedule(i,role)
            assert m['id']==actor['ids'][role]
            if version=='A':
                a=old[role]
                prev=floats(a['poses']).reshape(a['frames'],-1)[:,:53*7].reshape(a['frames'],53,7)[:,:,:3]
            else:
                assert row['parent']==sha(OUT/'A'/file.name)
                prev=get('A',stem,role)[1]
            distance=1000*np.sqrt(np.mean(np.square(signature(p)-signature(prev))))
            r=evidence(version,stem,role)
            r.update(stem=stem,role=role,poseRmsMm=round(float(distance),3),id=m['id'])
            assert distance>(5 if version=='A' else .12),r
            assert r['angle']<90 and r['foot']>=-.003 and r['tool']>=-.008 and r['grip']<.004,r
            if role in ('attack','follow'):
                e=m['event'];t0=e['tick'];tip=np.asarray(e['trajectory']);rel=tip-p[:,1]
                assert t0>0 and len(tip)==len(t) and e['at']<t[-1]
                assert np.all(np.diff(e['times'])>0)
                r['peakSpeed']=float(norm(np.gradient(tip,t,axis=0)).max())
                r['peakRelative']=float(norm(np.gradient(rel,t,axis=0)).max())
                r['contact']=float(t[t0]);r['reach']=e['reach']
                assert r['peakSpeed']>.15 and r['peakRelative']>.15
            if role=='follow':assert m['travel']>.45
            if role=='evade':assert m['travel']<-.85
            result.append(r)
        if i%8==7:print('readback',i+1,flush=True)
    out=dict(version=version,sha256=sha(folder/'manifest.json'),rows=result,files=play['files'])
    (OUT/(version+'-check.json')).write_text(json.dumps(out,indent=1),encoding='utf8')
    print(version,'Passed',len(result),'lowest pose change mm',min(r['poseRmsMm'] for r in result))
if __name__=='__main__':check(sys.argv[1])

