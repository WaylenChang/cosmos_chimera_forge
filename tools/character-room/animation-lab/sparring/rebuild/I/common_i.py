"""Version I. Never write to the source banks."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'H'))
import inertia as H
from inertia import *
ROOT_I=WORKP/'I'
def config(stem):
    w=H.config(stem)
    w.name=named(stem,'H')
    doc=load(path(stem,'H'))
    w.entries={a['name']:copy.deepcopy(a['extras']) for a in doc['animations']}
    w.tags=copy.deepcopy(doc['asset']['extras'])
    w.tags.update(stage='I',revision=22,motionParent=sha(path(stem,'H')))
    w.templates={r:w.entries[k] for r,k in w.roles.items()}
    w.links=w.tags['combinations']
    return w
def read(w,k,after=False):
    if not after:return H.read(w,k)
    t,p,q,it,e=get('B',named(w.stem,'I'),k)
    a=it[w.key]
    return (p[:,1].copy(),q,a[:,:3].copy(),matrix(a[:,3:7])),e

