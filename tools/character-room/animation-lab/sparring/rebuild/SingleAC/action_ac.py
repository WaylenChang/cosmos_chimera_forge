"""AC motion layer on the AB export. Use the same equipment and event clocks."""
from base_ac import *
from actions import BLADES,SHIELDS,PHASES,RUSH,STANCES,rotate,limb,finish
from motion import peak,aim
from stroke import pivot
from copy import deepcopy
from functools import lru_cache
from refine_w import shoes
from scipy.ndimage import maximum_filter1d
@lru_cache(None)
def grips(d):return np.load(AB/('grasp%d.npy'%d))
def digits_w(q,j,d,f):
    a=grips(d)
    u=np.clip(f,0,1)*(len(a)-1);i=np.minimum(u.astype(int),len(a)-2)
    q[:,j+1:j+16]=q[:,j,None]@matrix(mix(a[i],a[i+1],u-i))
def load_ab(s,slot):
    t,p,q,it,c=deepcopy(get('B',name(s,'AB'),slot))
    for k,v in it.items():
        j=14 if side(k)==1 else 37
        v[:,3:7]=quat(transpose(q[:,j])@matrix(v[:,3:7]))
    return t,p[:,1].copy(),q,it,c
def mount(q,h,it,c):
    p=fk(q,h)
    for k,v in it.items():
        d=side(k);j=14 if d==1 else 37
        if dagger(k):
            f=np.asarray(c['turns'][k],float)
            digits_w(q,j,d,f)
            rel=pivot(d,f)
        else:rel=matrix(v[:,3:7])
        v[:,:3]=p[:,j]+mul(q[:,j],seat(d,k))
        v[:,3:7]=quat(q[:,j]@rel)
def reach(q,h,feet):
    # Keep the support within knee extension. Use the pelvis for the
    # residual vertical compression, then reconstruct each moving leg.
    p=fk(q,h)
    extra=np.zeros(len(q))
    for j,goal in feet.items():
        off=p[:,j-2]-goal
        radius=norm(LOCAL[j,:3,3])+norm(LOCAL[j-1,:3,3])-.0003
        extra=np.maximum(extra,off[:,1]-np.sqrt(np.maximum(.001,radius**2-off[:,0]**2-off[:,2]**2)))
    h[:,1]-=gauss(maximum_filter1d(extra,5),1.1)
    for j,goal in feet.items():
        p=fk(q,h);swivel(q,p,j-2,goal)
def slip_correct(p,q,j):
    # Accumulate drift on the actual shoe vertex. Retire the correction
    # in the swing so the feet can exchange the support cleanly.
    y,step=shoes(p,q,j)
    support=np.maximum(y[:-1],y[1:])<.017
    cum=np.vstack([np.zeros(3),np.cumsum(step*support[:,None],0)])*[1,0,1]
    pad=np.r_[False,support,False].astype(int)
    shift=np.zeros_like(cum)
    for a,b in zip(np.where(np.diff(pad)==1)[0],np.where(np.diff(pad)==-1)[0]):
        center=cum[(a+b)//2]
        v=center-cum[a:b+1]
        if a==0:v-=v[0]
        if b==len(p)-1:v-=v[-1]
        shift[a:b+1]=v
        n=min(6,a);m=min(6,len(p)-b-1)
        if n:shift[a-n:a]+=smoothstep(np.arange(n)/n)[:,None]*v[0]
        if m:shift[b+1:b+1+m]+=(1-smoothstep(np.arange(1,m+1)/m))[:,None]*v[-1]
    return shift
def bake_action(s,slot):
    t,h,q,it,c=load_ab(s,slot)
    if 'spin' in slot:
        from skating import turns
        turns(s,q,h,it,c)
    elif slot=='atk_flurry':
        _,a,l,_,_=bake_action(s,'atk_flurry_start')
        _,b,r,_,_=bake_action(s,'atk_flurry_finish')
        h=np.vstack((a[:-1],b+a[-1]-b[0]));q=np.vstack((l[:-1],r))
    elif slot.startswith('atk_flurry_'):
        from wheel_ac import wheel
        wheel(slot,q,h,it,c)
    mount(q,h,it,c)
    t,h,q,it,c=finish(t,q,h,it,c,slot)
    c.update(note=c['id']+' · AB → AC',selected='AC')
    return t,h,q,it,c
