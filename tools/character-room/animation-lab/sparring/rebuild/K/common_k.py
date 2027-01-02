"""Frozen J controls and K readback. All times in native ticks unless noted."""
from pathlib import Path
import sys,csv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'J'))
import common_j as J
from common_j import *
from clearance_j import high
from stance9 import ranges9
ROOT_K=WORKP/'K'
def rows(file):
    with file.open(encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
def table(file,records):
    with file.open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(dict.fromkeys(k for row in records for k in row)))
        w.writeheader();w.writerows(records)
arms=[(r['stem'],r['name']) for r in rows(ROOT_J/'review.csv') if 'arm third difference' in r['notes']]
slides={(r['stem'],r['name']):float(r['H_mm']) for r in rows(ROOT_J/'remaining-vs-H.csv')}
assert len(set(arms))==32 and len(slides)==4
def config(stem):
    w=J.config(stem);w.name=named(stem,'J')
    src=path(stem,'J');doc=load(src)
    w.entries={a['name']:copy.deepcopy(a['extras']) for a in doc['animations']}
    w.tags=copy.deepcopy(doc['asset']['extras'])
    w.tags.update(stage='K',revision=24,motionParent=sha(src))
    w.templates={r:w.entries[k] for r,k in w.roles.items()}
    w.links=w.tags['combinations']
    source=json.loads((ROOT_J/(stem+'.json')).read_bytes())
    assert source['hash']==w.tags['motionParent']
    w.parent={k:v['after'] for k,v in source['cases'].items()}
    w.arms=[k for s,k in arms if s==stem];w.slides=[k for s,k in slides if s==stem]
    return w
def read(w,k,after=False):
    if not after:return H.read(w,k)
    t,p,q,it,e=get('B',named(w.stem,'K'),k)
    a=it[w.key]
    return (p[:,1].copy(),q,a[:,:3].copy(),matrix(a[:,3:7])),e
def ports(w):
    locks={k:np.zeros(e['frames'],bool) for k,e in w.entries.items()}
    for k,e in w.entries.items():
        locks[k][:2]=locks[k][-2:]=True
        if e.get('combo'):
            a,b=e['depart'],e['resume']
            locks[e['attack']][a-1:a+2]=True
            locks[e['target']][b-1:b+2]=True
    whole=w.roles[WH]
    for r,start,end in w.entries[whole]['phases']:locks[w.roles[r]]|=locks[whole][start:end+1]
    for k,e in w.entries.items():
        if e.get('entry') and w.sword:
            end=4*e['entry'][2]+1
            locks[k][end-2:end+2]=True
        if e.get('entry') and not w.sword:
            id,a,b=e['entry'];i=w.byid[id];t=slice(a*4,(a+b)*4+1)
            locks[i][t]|=locks[k][:b*4+1]
            locks[i][t][-2:]=True
            locks[k][:b*4+1]=True
    return locks
def beats(e):
    return (e.get('beats') or [e['event']['tick']]) if e.get('event') else []
def groups(v,threshold=14):
    return [(int(a),int(b),int(a+np.argmax(v[a:b]))) for a,b in ranges9(v>threshold)]
def spikes(x):
    p=points(x)
    return norm(np.diff(p[:,[13,14,36,37]],axis=0,n=3))*1000
def scorefeet(x):
    f=footprint(*dense(x)[:2])
    return [r['actualMm'] for r in slip(f,f).values()]

