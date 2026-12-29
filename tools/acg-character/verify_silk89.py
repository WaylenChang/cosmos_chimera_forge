"""Compare final dressed geometry at matched clocks, preserving all increases."""
import json
from hashlib import sha256


import numpy as np
from resume_amemori import ROOT, MODEL, GLB, check_climb

room = ROOT/'rain82silk89'
control = ROOT/'rain82motion88b'


def load(folder, player):
    receipt = json.loads((folder/'served.json').read_bytes())
    if receipt[MODEL] != GLB or receipt['studio.js'] != sha256((player/'studio.js').read_bytes()).hexdigest():
        raise ValueError(folder)
    return json.loads((folder/'result.json').read_bytes())['results']


def compare_contacts():
    changes = []
    totals = {}
    before = load(control/'check162011',control)
    after = load(room/'hit89',room)
    if len(before)!=8:
        raise ValueError('Expected four phases per clip')
    for a,b in zip(before,after,strict=True):
        if (a['name'],a['t']) != (b['name'],b['t']):
            raise ValueError('Clip or time drift')
        for key in sorted(a['hits'].keys() | b['hits'].keys()):
            x,y = a['hits'].get(key,0), b['hits'].get(key,0)
            if 'Draped silk' not in key:
                if x!=y:
                    raise ValueError('Unrelated mesh changed '+key)
                continue
            parts = key.split('|')
            other = [p.split('.')[0] for p in parts if not p.startswith('Draped silk')]
            group = other[0] if other else ('self' if len(parts)==1 else 'opposite')
            row = totals.setdefault(group,[0,0,0])
            row[0]+=x
            row[1]+=y
            row[2]+=int(y>x)
            if x!=y:
                changes.append([a['name'],a['t'],group,key,x,y])
    print(totals)
    print('New', [r for r in changes if not r[-2]])
    print('Self regressions', [r for r in changes if r[2]=='self' and r[-1]>r[-2]])
    return dict(totals=totals,changes=changes)


def compare_motion():
    old = load(room/'dense88',control)
    new = load(room/'replay89',room)
    for rows in [old,new]:
        check_climb(rows)
    stats = []
    for a,b in zip(old,new,strict=True):
        for field in ['name','j','t','bones','loads']:
            if a[field]!=b[field]:
                raise ValueError((field,a['name'],a['j']))
        for p,q in zip(a['values'],b['values'],strict=True):
            if p['n']!=q['n'] or p['columns'][-1]!=q['columns'][-1]:
                raise ValueError('Opening drift')
            x,y = [np.array(v['points']).reshape(9,15,3) for v in (p,q)]
            if not np.array_equal(x[-1],y[-1]):
                raise ValueError('Hem drift')
            stats.append(dict(clip=a['name'],j=a['j'],mesh=p['n'],area=q['area']/p['area'],
                              seam=q['seam'],beforeSeam=p['seam'],strain=q['strain'],beforeStrain=p['strain'],
                              drop=q['columns'][-1]['drop'],arm=q['armDistance'],
                              maxShift=float(np.linalg.norm(y-x,axis=2).max())))
    for k in ('area','seam','beforeSeam','drop','arm','maxShift','strain','beforeStrain'):
        samples=np.array([r[k] for r in stats])
        print(k,samples.min(axis=0),samples.mean(axis=0),samples.max(axis=0))
    for clip in sorted({r['name'] for r in old}):
        def speed(rows):
            seq=[r for r in rows if r['name']==clip]
            pts=np.array([[p['points'] for p in r['values']] for r in seq]).reshape(len(seq),4,9,15,3)
            return np.diff(pts[:,:,1:8,4:13,:],axis=0)/seq[1]['t']
        u,v=speed(old),speed(new)
        print(clip,'interior RMS speed ratio',np.linalg.norm(v)/np.linalg.norm(u),
              'relative velocity difference',np.linalg.norm(v-u)/np.linalg.norm(u))
    return stats


if __name__=='__main__':
    result=compare_contacts()
    result['motion']=compare_motion()
    (room/'comparison.json').write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf8')
