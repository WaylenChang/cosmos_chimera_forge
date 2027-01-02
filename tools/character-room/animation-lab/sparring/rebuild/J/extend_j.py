"""Open the line of attack from the ribs while the rear hand carries the butt."""
from finish_j import *
def wind(w,x,e,locked,base):
    t=e['event']['tick'];r=e['route'];a=x[3][:,:,1];j=np.arange(len(a))
    if r==WH or r==FINISH or base['angle']>65:return x,None
    # The held guard or the last locked windup can be earlier than a queued
    # resumption. End the new stroke before the next protected tangent.
    peak=max(0,t-36)+int(np.argmin(a[max(0,t-36):t]@a[t]))
    axis=unit(np.cross(a[t],a[peak]))
    if np.linalg.norm(axis)<.99:return x,None
    # Reduce axial spine twist on jumps. Keep lift and the established line
    # of delivery, and carry skull, fingers and tip around the chest together.
    axis=unit(axis*np.array([.8,1,.5]))
    begin,end=0,t-3
    for b,c in zip(np.flatnonzero(locked),np.flatnonzero(locked)[1:]):
        if b<peak<c:begin=int(b);end=min(int(c),end);break
    if end-begin<22:return x,None
    mid=min(end-16,max(begin+12,peak))
    mid=max(mid,t-36)
    if end-mid<10:return x,None
    ease=quint((j-max(begin,mid-30))/min(30,mid-begin))*quint((end-j)/(end-mid))
    if (ease[locked]>.000001).any():return x,None
    maximum=min(14 if w.family=='spear' else 11,(end-mid)*.64)
    if base['angle']>38:maximum*=.72
    for amount in [maximum,maximum*.63,maximum*.35]:
        z=copy7(x)
        rotate_upper(z,axis*(ease*np.deg2rad(amount))[:,None])
        # The arm draws back as the shoulder turns. Let the guiding hand
        # travel farther down the shaft than the hand at the butt.
        p=points(z);draw=ease[:,None]*np.deg2rad(amount)*.45
        z[2][:]-=draw*a[t]
        for arm,side in HANDS:
            target=p[:,arm]-draw*a[t]
            if arm==37:target+=z[3][:,:,1]*draw*.48
            if (norm(target-p[:,arm-2])>.46298).any():break
            restore_bend(z[1],p,arm,side,target,0,ease,p)
        else:
            for v,u in zip(z,x):v[ease==0]=u[ease==0]
        if np.max(norm(np.cross(z[3][:,:,1],points(z)[:,14]+off(z[1][:,14],1,w.radius)-z[2])))>.00015:continue
        if (norm(target-p[:,arm-2])>.46298).any():continue
        for v,u in zip(z,x):v[locked]=u[locked]
        b,_=measure(w,z,e)
        if b['step']>max(base['step']+.22,9) or high(z)>high(x)+.04:continue
        if b['angle']<base['angle']+1.5 or b['drawMm']<base['drawMm']-7:continue
        if b['floorMm']<.3 or b['crossings'] or b['halfGripMm']>max(.4,base['halfGripMm']+.06):continue
        if b['tipStep']>base['tipStep']+.29 or b['armJerkMm']>base['armJerkMm']+.35:continue
        if b['bodyStep']>base['bodyStep']+.17 or b['velocity']>base['velocity']+1.5:continue
        if norm(np.array(b['velocityAt'])-base['velocityAt'])>.001:continue
        return z,[base['angle'],b['angle'],base['drawMm'],b['drawMm'],begin,mid,end]
    return x,None
if __name__=='__main__':
    for stem in ['spear_2h','banner_2h']:
        w=config(stem);locks=pins(w)
        for r,k in w.roles.items():
            if not w.entries[k].get('event') or r==WH:continue
            x,e=read(w,k,True);z,log=wind(w,x,e,locks[k],measure(w,x,e)[0])
            if log:print(stem,r,np.round(log,1))
