"""Inspect direct skin coverage, paired hand-local fingertip motion and neck landmarks."""
import hashlib
import json
from pathlib import Path
import numpy as np
from build_static_fitting import read, art, PROFILES
from fitting_digits import DIGITS, PARTS


def check(folder, role, baseline=False):
    path = folder / (role+'.glb')
    g, blob = read(path)
    def values(i):
        a = g['accessors'][i]
        v = g['bufferViews'][a['bufferView']]
        assert not v.get('byteStride')
        n = {'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        return np.frombuffer(blob, {5123:'<u2',5126:'<f4',5125:'<u4'}[a['componentType']],
            n*a['count'], v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    joints = g['skins'][0]['joints']
    names = [g['nodes'][i]['name'] for i in joints]
    clips = json.loads((folder/(role+'-motion.json')).read_bytes())
    assert [c[0] for c in clips] == [a['name'] for a in g['animations']]
    frames = np.fromfile(folder/(role+'-motion.bin'),'<f4').reshape(sum(c[1] for c in clips),-1)
    mats = frames[:,:-6].reshape(len(frames),len(names),4,4).astype(float)
    ranges = np.cumsum([0]+[c[1] for c in clips])
    def pose(p,j,w):
        return sum(w[k]*(p@mats[:,i,:3,:3]+mats[:,i,3,:3]) for k,i in enumerate(j) if w[k]>0)
    def summary(v):
        i = int(np.argmax(v))
        c = np.searchsorted(ranges,i,side='right')-1
        return dict(min=float(min(v)),max=float(max(v)),clip=clips[c][0],time=min((i-ranges[c])/12,clips[c][2]))
    tally = np.zeros(len(names),int)
    layers = {}
    neck = {}
    for m in g['meshes']:
        for pr in m['primitives']:
            a = pr['attributes']
            if 'JOINTS_0' not in a:continue
            j,w = [values(a[k]) for k in ('JOINTS_0','WEIGHTS_0')]
            assert np.allclose(w.sum(1),1) and w.min()>=-1e-6 and j.max()<len(names)
            tally += np.bincount(j[w>0],minlength=len(names))
    for n in g['nodes']:
        if 'mesh' not in n:continue
        label=n['name'].split('.')[0]
        if label not in ('Fitting surface','Finger','Exposed fingertip','Thumb','Neck') and not label.startswith('Porcelain'):continue
        a = g['meshes'][n['mesh']]['primitives'][0]['attributes']
        p,j,w = [values(a[k]) for k in ('POSITION','JOINTS_0','WEIGHTS_0')]
        if role=='roen' and label.startswith('Porcelain'):
            i=p[:,1].argmin()
            anchor=np.array([0,PROFILES[role][1],0])
            chest=mats[:,names.index('UpperChest')]
            neck['chinToChestAnchorMm']=summary(1000*np.linalg.norm(pose(p[i],j[i],w[i])-(anchor@chest[:,:3,:3]+chest[:,3,:3]),axis=1))
            neck['restChinAboveArmMm']=float((p[i,1]-anchor[1])*1000)
        if label=='Neck':
            if role=='roen':
                ends=[]
                for y in [p[:,1].min(),p[:,1].max()]:
                    ix=np.where(abs(p[:,1]-y)<.001)[0]
                    ends.append(np.mean([pose(p[i],j[i],w[i]) for i in ix],axis=0))
                neck['dressedEndDistanceMm']=summary(1000*np.linalg.norm(ends[1]-ends[0],axis=1))
            continue
        if baseline or label.startswith('Porcelain'):continue
        layer='body' if label=='Fitting surface' else 'dressed'
        result=layers.setdefault(layer,{})
        for side in ['Left','Right']:
            hand=mats[:,names.index(side+'Hand')]
            for digit in DIGITS:
                key=side+digit
                ids=[names.index(key+part) for part in PARTS]
                if not np.any((j==ids[-1])&(w>.3)):continue
                assert all(np.any((j==k)&(w>.05)) for k in ids),key
                ix=np.where(np.any((j==ids[-1])&(w>.3),axis=1))[0]
                i=ix[abs(p[ix,0]).argmax()]
                local=np.einsum('fi,fij->fj',pose(p[i],j[i],w[i])-hand[:,3,:3],np.linalg.inv(hand[:,:3,:3]))
                motion=1000*np.linalg.norm(local-p[i],axis=1)
                travel=[float(1000*np.linalg.norm(np.ptp(local[l:h],axis=0))) for l,h in zip(ranges,ranges[1:])]
                result[key]=dict(offsetMm=summary(motion),movingClips=sum(t>.1 for t in travel),rangeMm=travel)
        if layer=='body':assert len(result)==10
    if not baseline:
        for layer in ['body','dressed']:
            assert len(layers[layer])==10 and all(v['movingClips']>0 for v in layers[layer].values())
    # Distinguish ancestors and socket drivers from unmapped deformers.
    parents={child:i for i in joints for child in g['nodes'][i].get('children',[]) if child in joints}
    effective=set()
    for i,count in zip(joints,tally):
        if count:
            while i not in effective:
                effective.add(i)
                if i not in parents:break
                i=parents[i]
    animated={c['target']['node'] for a in g['animations'] for c in a['channels']}
    inventory={name:dict(direct=int(count),animated=i in animated,
        use='skin' if count else 'ancestor' if i in effective else 'socket' if name.startswith('Socket') else 'no skin path')
        for i,count,name in zip(joints,tally,names)}
    return dict(joints=inventory,hash=hashlib.sha256(path.read_bytes()).hexdigest(),clips=[c[0] for c in clips],
                directWeights=dict(zip(names,tally.tolist())),tips=layers,neck=neck)


if __name__=='__main__':
    import sys
    for role in sys.argv[1:] or PROFILES:
        if role not in PROFILES:raise ValueError(role)
        data=check(art/'fitting',role)
        if role=='roen':
            data['priorNeck']=check(art/'pre-roen-neck/fitting',role,True)['neck']
            print(data['priorNeck'],data['neck'])
        from collections import Counter
        print(Counter(v['use'] for v in data['joints'].values()))
        print(role,sum(v>0 for v in data['directWeights'].values()),{k:[v['movingClips'] for v in row.values()] for k,row in data['tips'].items()})
        (art/'fitting'/(role+'-articulation.json')).write_text(json.dumps(data,indent=1))
