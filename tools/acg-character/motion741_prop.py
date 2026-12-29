"""Balanced 741 pole scythe. Y runs from butt to head, Z along the hook."""
import motion620_prop as old
import numpy as np
from types import SimpleNamespace
from hashlib import sha256
from functools import lru_cache

REAP=old.REAP
CHAIN=old.CHAIN
shape=old.shape
GRIP=old.GRIP
SCALE=.095
HEEL=-.19
HEAD=1.08

def mass(mesh,density):
    xyz,_,idx=mesh
    a,b,c=xyz[idx].transpose(1,0,2)
    volume=np.einsum("ij,ij->i",a,np.cross(b,c))/6
    centre=(volume[:,None]*(a+b+c)).sum(0)/(4*volume.sum())
    return dict(density_kg_m3=density,litres=abs(volume.sum())*1000,kg=abs(volume.sum())*density,centre_m=centre.tolist())

@lru_cache(None)
def parts():
    blade=old.blade(HEAD,1)
    blade[0][:,0]*=SCALE
    return dict(
        shaft=(old.lathe([(HEEL,GRIP),(.43,GRIP),(.74,.014),(HEAD-.053,.0115)],old.WOOD),660),
        socket=(old.lathe([(HEAD-.053,.014),(HEAD-.041,.014),(HEAD-.035,.012),(HEAD+.02,.012)],old.BRASS),1200),
        blade=(blade,7800),
        heel=(old.lathe([(-.217,.018),(-.212,.021),(-.193,.021),(-.19,.018)],old.BRASS),7800))

def weigh(data):
    p={name:mass(*part) for name,part in data.items()}
    total=sum(r['kg'] for r in p.values())
    ctr=sum(r['kg']*np.asarray(r['centre_m'])for r in p.values())/total
    return dict(parts=p,total_kg=total,gravity_m=ctr.tolist())

def original():
    return weigh(dict(shaft=(old.shaft(-.19,1.08,GRIP,old.WOOD),650),
        heel=(old.shaft(-.205,-.19,.022,old.BRASS),8450),
        socket=(old.shaft(1.027,1.102,.022,old.BRASS),8450),
        blade=(old.blade(1.08,1),7800)))

@lru_cache(None)
def geometry(k=REAP):
    assert k==REAP
    return old.merge([m for m,rho in parts().values()])

def model(k):
    return SimpleNamespace(PIN=sha256(geometry(k)[0].tobytes()).hexdigest(),ASSET="741 balanced scythe",SCALE=1.)

LEFT=-.084
RIGHT=.336

def seat(side,k=REAP):
    return LEFT if side=="Left" else RIGHT

def palm(s,k=REAP):
    a,b=old.palm(s,k)
    a[1]=LEFT if s==1 else RIGHT
    return a,b
