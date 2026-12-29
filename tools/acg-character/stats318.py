"""Summarize matched samples without averaging away newly affected cuts."""
from check318 import room,ref
import sys,json,statistics,math,csv
from pathlib import Path
out=room.parent/('focus318_'+(sys.argv[1] if __name__=='__main__' and len(sys.argv)>1 else 'slide'))
def summarize():
    data=json.loads((out/'details.json').read_bytes())
    rows=list(csv.DictReader((out/'pieces.csv').open(encoding='utf-8-sig')))
    rows.sort(key=lambda r:tuple(r[k] for k in ('action','step','piece','version')))
    assert len(rows)==1890 and all(a['version']=='317' and b['version']=='318' and all(a[k]==b[k] for k in ('action','step','piece')) for a,b in zip(rows[::2],rows[1::2]))
    pairs=[p for group in data.values() for p in group]
    for k,v in [*data.items(),('all',pairs)]:
        print(k,[[sum(ref.metrics(r)[j] for r in side) for j in range(3)] for side in zip(*v)],'fit median',*[round(statistics.median(r['fitMs'] for r in side)) for side in zip(*v)])
        print('lost,new',*[sum((ref.contacts(p[h])-ref.contacts(p[1-h])).total() for p in v) for h in (0,1)])
    for part in ('Red skirt','Over skirt','Apron','all'):
        items=[(a,b) for a,b in zip(rows[::2],rows[1::2]) if part=='all' or pairs[0][0]['extra'][a['piece']]['part']==part]
        print(part,'thigh',*[sum(int(p[h]['hits']) for p in items) for h in (0,1)])
        for key in ('warp','liningWarp','extension','compression','gauge','waistGapDelta','hemGapDelta','pinVs317','hemVs317'):
            def value(r):return abs(float(r[key] or 0))
            peak=max(items,key=lambda p:value(p[1])-value(p[0]))
            print(key,*[round(max(value(p[h]) for p in items),5) for h in (0,1)],'delta',round(value(peak[1])-value(peak[0]),5),*[peak[1][k] for k in ('action','step','piece')])
    for k in ('trim','hardware','strap'):
        print(k,*[max(p[h]['extension'][k] for p in pairs) for h in (0,1)])
    for key in ('hits','reverse','opposed'):
        worse=[(int(b[key])-int(a[key]),a['action'],a['step'],a['piece']) for a,b in zip(rows[::2],rows[1::2]) if int(b[key])>int(a[key])]
        print(key,len(worse),sorted(worse,reverse=True)[:4])
    print('newly hit',[(a['action'],a['step'],a['piece'],b['hits']) for a,b in zip(rows[::2],rows[1::2]) if not int(a['hits']) and int(b['hits'])])
    for name,group in data.items():
        print(name,'stage counts', [sum(sum(trace[k] for trace in b['trace'].values()) for a,b in group) for k in (0,1,2,-1)])
        print('step to step hem max mm',*[round(max(math.dist(x,y)*1000 for p,q in zip(group,group[1:]) if q[h]['step']==p[h]['step']+1 for key,e in p[h]['extra'].items() for x,y in zip(e['hem'],q[h]['extra'][key]['hem'])),2) for h in (0,1)])
if __name__=='__main__':summarize()
