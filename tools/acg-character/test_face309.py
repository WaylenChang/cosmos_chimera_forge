from report292 import read,np,geometry,norm,json
from cloth307 import room
from pathlib import Path
import subprocess
from functools import lru_cache

@lru_cache(None)
def data(c):return read(room,c)
for line in subprocess.check_output(['node',Path(__file__).with_suffix('.cjs'),room]).splitlines():
    c,j,k,delta,lining=json.loads(line)
    d=data(c);info=d['cuts'][k];v=next(s['walls'][k] for s in d['results'] if s['j']==j)
    p=np.array(v).reshape(2,-1,info['width'],3);q=np.array(info['rest']).reshape(p.shape)
    lengths=lambda a:np.abs(norm(np.diff(a[1],axis=0)).sum(axis=0)-norm(np.diff(q[1],axis=0)).sum(axis=0)).max()*1000
    b=p.copy();b[1]=np.array(lining).reshape(b[1].shape)
    a0,r0,o0=geometry(info,p);a1,r1,o1=geometry(info,b)
    assert not (r1&~r0).any() and not (o1&~o0).any()
    print(c,j,k,sum(o0),sum(o1),np.round([lengths(p),lengths(b),delta*1000],4))
