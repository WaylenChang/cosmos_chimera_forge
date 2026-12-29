"""Verify the selected room against both controls and all recorded identities."""
from collections import Counter
import hashlib
from urllib.request import urlopen
from resume_cut319 import collect,compare,ref,root,SETS,MODEL,GLB,require
from survey320 import room,candidate

PIN='021ecab814db4852f9059547f9168437020c1fb688b60fd605d1f0df682de106'

def audit():
    code=candidate().encode()
    require(hashlib.sha256(code).hexdigest()==PIN and (room/'studio.js').read_bytes()==code,'Room drift')
    for name,pin in [('studio.js',PIN),(MODEL,GLB)]:
        with urlopen('http://127.0.0.1:19121/'+name,timeout=15) as r:
            require(hashlib.sha256(r.read()).hexdigest()==pin,name)
    old=collect(SETS)
    ref.PINS[320]=(19121,PIN)
    clips=ref.load(320,'pair')|ref.load(320,'checks')
    require(set(clips)==set(old),'Incomplete four-action set')
    rows=[[],[],[]]
    changes=Counter()
    for name,c in clips.items():
        a,b,*_=old[name]
        list(compare(a,c))
        for x,y,lost,new in compare(b,c):
            require(not lost and not new,(name,x['step'],lost,new))
            for key,p in y['pieces'].items():
                for j in (4,5):
                    if p[j]>x['pieces'][key][j]:
                        changes[name,x['step'],key,j]=p[j]-x['pieces'][key][j]
                for k in ['anchor','hem']:
                    require(x['extra'][key][k]==y['extra'][key][k],(key,k))
        for dest,clip in zip(rows,[a,b,c],strict=True):
            dest.extend(clip['rows'])
        print(name,c['advanced'],len(c['rows']),[sum(ref.metrics(r)[k] for r in c['rows']) for k in range(3)])
    print('increased per-piece orientation counts',changes)
    for v,data in enumerate(rows,318):
        print(v,[sum(ref.metrics(r)[k] for r in data) for k in range(3)],max((r['extension']['Over skirt'],r['step']) for r in data))
    for j in (0,1,2,3,6):
        print('peak increase vs 319',j,max((abs(y['pieces'][k][j])-abs(x['pieces'][k][j]),k,x['step']) for x,y in zip(*rows[1:],strict=True) for k in x['pieces']))
if __name__=='__main__':audit()
