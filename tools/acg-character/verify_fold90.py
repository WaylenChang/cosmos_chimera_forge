"""Validate final dressed geometry, timing, support loads and contact regressions."""
import json
from hashlib import sha256
import numpy as np
from resume_amemori import ROOT, check_climb, MODEL, GLB

room=ROOT/'rain82silk90'
control=ROOT/'rain82silk89'


def load(folder,player):
    pins=json.loads((room/folder/'served.json').read_bytes())
    if pins[MODEL]!=GLB or pins['studio.js']!=sha256((player/'studio.js').read_bytes()).hexdigest():
        raise ValueError(folder)
    return json.loads((room/folder/'result.json').read_bytes())['results']


def contacts():
    old=json.loads((room/'snap/classified.json').read_bytes())
    new=load('hit90',room)
    changes=[]
    counts={}
    for a,b in zip(old,new,strict=True):
        if (a['name'],a['t'])!=(b['name'],b['t']):
            raise ValueError('Clock drift')
        for k in sorted(a['hits'].keys()|b['hits'].keys()):
            x,y=a['hits'].get(k,0),b['hits'].get(k,0)
            if 'Draped silk' not in k:
                if x!=y:
                    raise ValueError('Unrelated change '+k)
                continue
            other=[p.split('.')[0] for p in k.split('|') if 'Draped silk' not in p]
            label=other[0] if other else ('separate' if k.startswith('separate:') else 'opposite' if '|' in k else 'self')
            totals=counts.setdefault(label,[0,0,0])
            totals[0]+=x
            totals[1]+=y
            totals[2]+=int(y>x)
            if x!=y:
                changes.append([a['name'],a['t'],k,x,y])
    print(counts)
    print('New', [r for r in changes if not r[-2]])
    return dict(counts=counts,changes=changes)


def compare():
    old=load('dense89',control)
    new=load('dense90',room)
    for rows in (old,new):
        check_climb(rows)
    stats=[]
    for a,b in zip(old,new,strict=True):
        for field in ['name','j','t','bones','loads']:
            if a[field]!=b[field]:
                raise ValueError((field,a['name'],a['j']))
        for p,q in zip(a['values'],b['values'],strict=True):
            if p['n']!=q['n'] or p['columns'][-1]!=q['columns'][-1]:
                raise ValueError('Opening drift')
            x,y=[np.array(v['points']).reshape(9,15,3) for v in (p,q)]
            ratio=lambda field:(np.array(q[field])/p[field]).tolist()
            stats.append(dict(clip=a['name'],j=a['j'],mesh=p['n'],area=ratio('area'),
                bands=ratio('bands')[:2],paths=ratio('paths'),seam=q['seam'],
                cut=(np.array(q['bands'][:2])/q['bands'][2:]).tolist(),
                oldCut=(np.array(p['bands'][:2])/p['bands'][2:]).tolist(),
                strain=q['strain'],oldStrain=p['strain'],peak=q['maxEdge'],oldPeak=p['maxEdge'],
                drop=q['columns'][-1]['drop'],arm=q['armDistance'],
                shift=float(np.linalg.norm(y-x,axis=2).max())))
    for k in list(stats[0])[3:]:
        arr=np.array([r[k] for r in stats])
        print(k,arr.min(axis=0),arr.mean(axis=0),arr.max(axis=0))
    for k in ['strain','peak']:
        print(k,'increases',sum(r[k]>r['oldPeak'] if k=='peak' else r[k][-1]>r['oldStrain'][-1] for r in stats))
    speed={}
    for clip in sorted({r['name'] for r in old}):
        def velocity(rows):
            seq=[r for r in rows if r['name']==clip]
            pts=np.array([[p['points'] for p in r['values']] for r in seq]).reshape(len(seq),4,9,15,3)
            return np.diff(pts[:,:,1:8,4:13,:],axis=0)/seq[1]['t']
        u,v=velocity(old),velocity(new)
        speed[clip]=[np.linalg.norm(v)/np.linalg.norm(u),np.linalg.norm(v-u)/np.linalg.norm(u)]
    print(speed)
    return dict(rows=stats,speed=speed)


if __name__=='__main__':
    result=contacts()
    result.update(compare())
    (room/'comparison.json').write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf8')
