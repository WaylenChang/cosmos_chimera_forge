"""Immutable I inputs and an isolated J destination."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'I'))
from path_i import *
from audit_i import measure
from build_h import combine_phases,store,save_sword
from repair_i import bend
ROOT_J=WORKP/'J'

def config(stem):
    w=H.config(stem)
    w.name=named(stem,'I')
    doc=load(path(stem,'I'))
    w.entries={a['name']:copy.deepcopy(a['extras']) for a in doc['animations']}
    w.tags=copy.deepcopy(doc['asset']['extras'])
    w.tags.update(stage='J',revision=23,motionParent=sha(path(stem,'I')))
    w.templates={r:w.entries[k] for r,k in w.roles.items()}
    w.links=w.tags['combinations']
    source=json.loads((ROOT_I/(stem+'.json')).read_bytes())
    assert source['hash']==w.tags['motionParent']
    w.parent={k:v['after'] for k,v in source['cases'].items()}
    w.previous={k:v['before'] for k,v in source['cases'].items()}
    return w

def read(w,k,after=False):
    if not after:return H.read(w,k)
    t,p,q,it,e=get('B',named(w.stem,'J'),k)
    a=it[w.key]
    return (p[:,1].copy(),q,a[:,:3].copy(),matrix(a[:,3:7])),e
