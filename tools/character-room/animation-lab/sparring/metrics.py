"""Read exported channels back and verify A/B rigid registration, time spans and artifact identity."""
from rig import *
from collections import Counter
def tracks(file):
    g=load(file);buf=file.read_bytes()
    offset=28+struct.unpack_from('<I',buf,12)[0]
    def arr(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
        assert a['componentType']==5126
        w={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        return np.frombuffer(buf,'<f4',a['count']*w,offset+v['byteOffset']).reshape(-1,w)
    assert [o['name'] for o in g['nodes'][:N]]==BONES
    assert g['skins'][0]['joints']==list(range(53))
    result={}
    for a in g['animations']:
        data={};duration=0
        for c in a['channels']:
            s=a['samplers'][c['sampler']];target=c['target']
            t=arr(s['input']).ravel();v=arr(s['output'])
            assert len(t)==len(v) and np.all(np.diff(t)>0) and t[0]==0 and np.isfinite(v).all()
            duration=max(duration,t[-1])
            data[target['node'],target['path']]=v
        assert abs(a['extras']['duration']-duration)<1e-5
        result[a['name']]=data
    return result
def verify():
    summary=Counter();poses={};minimum={};wet={}
    for version in ['A','B','library','video']:
        folder=OUT/version;doc=json.loads((folder/'manifest.json').read_bytes())
        if 'pins' in doc:assert BANK['pins']==doc['pins']
        for row in doc['rows']:
            f=folder/(row['stem']+'.glb')
            assert sha(f)==row['sha256']
            data=tracks(f)
            summary[version+'Files']+=1;summary[version+'Takes']+=len(data)
            if version not in ['A','B']:continue
            assert set(data)==set(row['clips'])
            for role,take in data.items():
                k=(row['stem'],role);c=row['clips'][role]
                if version=='A':poses[k]=take
                else:
                    orig=poses[k];delta=take[1,'translation']-orig[1,'translation']
                    assert take.keys()==orig.keys()
                    for (j,path),v in take.items():
                        d=v-orig[j,path]
                        if path=='translation' and j>=N:
                            d=d-delta
                            summary['checkedPropSamples']+=len(d)
                            summary['maxRegistrationMicrons']=max(summary['maxRegistrationMicrons'],float(np.abs(d).max())*1e6)
                        elif j==1 and path=='translation':continue
                        assert np.abs(d).max()<2e-6,(k,j,path)
                    assert c['floorMin']>=.00149
                    assert abs(c['travel'])>.1 or role!='follow'
                    if role=='follow' and c['travel']==.82:summary['forwardMotion']+=1
                    summary['bodyKeys']+=c['frames']
                minimum[version]=min(c['floorMin'],minimum.get(version,100))
                wet[version]=wet.get(version,0)+int(c['floorMin']<0)
        print('readback',version,summary[version+'Files'],summary[version+'Takes'],flush=True)
    screen=json.loads((OUT/'review.json').read_bytes())
    assert len(screen)==179 and all(r['hashOK'] for r in screen)
    tests=json.loads((OUT/'checks.json').read_bytes())
    report=dict(summary=dict(summary),minimum=minimum,belowFloor=wet,pairs=tests,rig=dict(joints=N,triangles=len(INDEX)//3,vertices=len(BODY['POSITION'])))
    print(json.dumps(dict(summary=dict(summary),minimum=minimum,belowFloor=wet)))
    (OUT/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':verify()
