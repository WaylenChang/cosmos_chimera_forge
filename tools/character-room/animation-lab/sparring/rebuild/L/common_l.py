"""Read K with inherited IDs, clocks and routes. Export to L only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'K'))
import common_k as K
from common_k import *
ROOT_L=WORKP/'L'
def config(stem):
    w=K.config(stem);w.name=named(stem,'K')
    src=path(stem,'K');doc=load(src)
    w.entries={a['name']:copy.deepcopy(a['extras']) for a in doc['animations']}
    w.tags=copy.deepcopy(doc['asset']['extras'])
    w.tags.update(stage='L',revision=25,motionParent=sha(src))
    w.templates={r:w.entries[k] for r,k in w.roles.items()}
    w.links=w.tags['combinations']
    source=json.loads((ROOT_K/(stem+'.json')).read_bytes())
    assert source['hash']==w.tags['motionParent']
    w.parent={k:v['after'] for k,v in source['cases'].items()}
    return w
def read(w,k,after=False):
    if not after:return K.read(w,k,True)
    t,p,q,it,e=get('B',named(w.stem,'L'),k)
    a=it[w.key]
    return (p[:,1].copy(),q,a[:,:3].copy(),matrix(a[:,3:7])),e
