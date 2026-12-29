"""Shared 746 physical layout with a light socket and a wider physical grip."""
from functools import lru_cache
import numpy as np
import motion742_prop as shared
from motion742_prop import shape,GRIP
FRONT,SWEEP=['chr_atk_axe_hammer_2h_'+x for x in ('front','sweep')]
IDLE,BLOCK=['chr_wpn_axe_hammer_2h_'+x for x in ('idle','block')]
EVENT={FRONT:16,SWEEP:18,IDLE:30,BLOCK:15}
WIDTH=.49
LEFT,RIGHT=-WIDTH/2,WIDTH/2
SHIFT=RIGHT-shared.RIGHT
TAIL=shared.TAIL-SHIFT
CAP=TAIL+.030
R=.020
def palm(s):
    x,H=shared.palm(s)
    x[1]=s*LEFT
    return x,H
def alias(k):
    return ('chr_atk_melee_burst' if k==BLOCK else 'chr_atk_melee_front') if k in EVENT else k
@lru_cache(None)
def geometry(k):
    v,c,f=shared.geometry(alias(k))
    v=v.copy()
    # Change only the separate cap. Continue the wooden grip to the socket.
    assert np.isclose(v[-192:,1].min(),shared.TAIL)
    u=v[:-192]
    if model(k)==shared.hammer:
        u[u[:,1]<-.25,1]-=.024
    else:
        u[u[:,1]<-.25,1]=-.294
    v[-192:,0::2]*=R/shared.R
    v[-192:,1]=np.where(v[-192:,1]<-.3,shared.TAIL,shared.TAIL+.030)
    v[:,1]-=SHIFT
    return v,c,f
def model(k):return shared.model(alias(k))
def mark(k):return shared.mark(alias(k))-np.array([0.,SHIFT,0.])
