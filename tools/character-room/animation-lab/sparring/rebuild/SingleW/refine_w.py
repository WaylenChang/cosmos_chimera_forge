"""Refine a pinned V export, leaving its timing and prop rotations intact."""
from base_w import *
from scipy.ndimage import gaussian_filter1d as gauss
from motion import aim,ease
def swivel(q,p,j,target):
    # Project onto the two-link annulus with the donor's bend plane.
    a,b,c=(p[:,ix] for ix in range(j,j+3))
    la,lb=(float(norm(LOCAL[ix,:3,3])) for ix in [j+1,j+2])
    d=unit(target-a);r=norm(target-a).clip(abs(la-lb)+.002,la+lb-.0001)
    u=(la*la-lb*lb+r*r)/(2*r)
    normal=unit((b-a)-dot(b-a,unit(c-a))[:,None]*unit(c-a))
    normal=unit(normal-dot(normal,d)[:,None]*d)
    m=d*u[:,None]+normal*np.sqrt(np.maximum(0,la*la-u*u))[:,None]
    q[:,j]=aim(b-a,m)@q[:,j];q[:,j+1]=aim(c-b,r[:,None]*d-m)@q[:,j+1]
def shoes(p,q,j):
    verts=vertices(j)
    pt=p[:,j,None]+(verts@transpose(q[:,j]))
    toe=p[:,j+1,None]+(vertices(j+1)@transpose(q[:,j+1]))
    pt=np.concatenate([pt,toe],axis=1)
    ix=pt[:,:,1].argmin(1)
    lo=pt[np.arange(len(pt)),ix,1]
    step=pt[np.arange(1,len(pt)),ix[:-1]]-pt[np.arange(len(pt)-1),ix[:-1]]
    return lo,step
def support(q,h):
    p=fk(q,h)
    for j in (9,32):
        low,step=shoes(p,q,j)
        v=norm(step[:,[0,2]])
        speed=gauss(np.r_[v,v[-1]],1.4,mode='nearest')
        # Distinguish stance from a low passing shoe. Retain the forward
        # momentum in the swing rather than planting a travelling ankle.
        on=(low<.034)&(low<=shoes(p,q,41-j)[0]+.009)&(speed<.005)
        correction=np.zeros_like(h)
        for start,end in np.flatnonzero(np.diff(np.r_[False,on,False])).reshape(-1,2):
            if end-start<4:continue
            path=np.cumsum(np.vstack([np.zeros(3),step[start:end-1]]),0)*[1,0,1]
            off=np.median(path,axis=0)-path
            off*=np.minimum(1,.10/np.maximum(1e-8,norm(off)))[:,None]
            correction[start:end]=off
            for k in range(1,10):
                if start>=k and not on[start-k]:correction[start-k]=off[0]*(1-k/10)
                if end+k-1<len(p) and not on[end+k-1]:correction[end+k-1]=off[-1]*(1-k/10)
        correction=gauss(correction,1.25,axis=0,mode='nearest')
        pressure=gauss(on.astype(float),2.5)
        correction[:,1]=(.001-low)*pressure
        clearance=ease((speed-.0025)/.004)*np.maximum(0,.022-low)
        correction[:,1]+=gauss(clearance,2,mode='nearest')
        target=p[:,j]+correction
        swivel(q,p,j-2,target)
        # Residual reach errors at full extension cannot be fixed by lengthening a shin.
        pos=fk(q,h);lo,step2=shoes(pos,q,j)
        for start,end in np.flatnonzero(np.diff(np.r_[False,lo<.012,False])).reshape(-1,2):
            if end-start<3:continue
            path=np.cumsum(np.vstack([np.zeros(3),step2[start:end-1]]),0)*[1,0,1]
            offset=np.median(path,axis=0)-path
            target[start:end]+=offset*np.minimum(1,.018/np.maximum(norm(offset),1e-8))[:,None]
        swivel(q,pos,j-2,target)
        # Re-evaluate heel and toe witnesses after the solve. Pin the active
        # contact patch through its stance and roll off before the swing.
        for _ in range(3):
            pos=fk(q,h);y,v=shoes(pos,q,j)
            adjust=np.zeros_like(h)
            for start,end in np.flatnonzero(np.diff(np.r_[False,y<.014,False])).reshape(-1,2):
                if end-start<3:continue
                path=np.cumsum(np.vstack([np.zeros(3),v[start:end-1]]),0)*[1,0,1]
                d=np.median(path,axis=0)-path
                adjust[start:end]=d*np.minimum(1,.038/np.maximum(norm(d),1e-8))[:,None]
            adjust=gauss(adjust,1.75,axis=0,mode='nearest')
            adjust[:,1]=np.maximum(0,.001-y)
            swivel(q,pos,j-2,pos[:,j]+adjust)
        pos=fk(q,h)
        y,_=shoes(pos,q,j)
        swivel(q,pos,j-2,pos[:,j]+col(0*y,np.maximum(0,.001-y),0*y))
def temper(q,j):
    # Balance axial velocity across both links. Rotation around local X
    # leaves elbow, wrist, digits and working point exactly in place.
    # Remove accumulated axial winding before optimizing individual steps.
    # Keep the original world-space endpoints of both links and wrap the final
    # orientation to its nearest equivalent. No angular change reaches the palm.
    for k in (j-2,j-1):
        x=q[:,k].copy()
        velocity=R.from_matrix(x[1:]@transpose(x[:-1])).as_rotvec()
        accumulated=np.r_[0,np.cumsum(dot(velocity,x[:-1,:,0]))]
        if np.ptp(accumulated)<1.45:continue
        u=np.linspace(0,1,len(q))
        target=accumulated[-1]-2*np.pi*np.round(accumulated[-1]/(2*np.pi))
        residual=accumulated-accumulated[-1]*ease(u)
        roll=target*ease(u)-accumulated+.32*np.tanh(residual)
        q[:,k]=x@spin(np.rad2deg(roll),0,0)
    def rate(a,b):
        x=transpose(a)@b
        return R.from_matrix(x[1:]@transpose(x[:-1])).as_rotvec()
    def cost():
        v=np.stack([rate(q[:,i-1],q[:,i]) for i in (j-2,j-1,j)],1)
        return np.max(norm(v[:,1:])),np.sum(v*v),v
    for _ in range(3):
        for k in [j-1,j-2]:
            base=q[:,k].copy();best=base
            peak0,energy,v=cost()
            left=v[:,k-j+2];right=v[:,k-j+3]
            axis=(transpose(q[:-1,k-1])@q[:-1,k])[:,:,0]
            drift=np.r_[0,np.cumsum(.5*(right[:,0]-dot(left,axis)))]
            roll=(drift-gauss(drift,9,mode='nearest')).clip(-.58,.58)
            for factor in [1.,.48]:
                q[:,k]=base@spin(np.rad2deg(roll*factor),0,0)
                top,e,_=cost()
                if top<=peak0+.0001 and e<energy:
                    peak0,energy=top,e;best=q[:,k].copy()
            q[:,k]=best
def refine(s,slot):
    t,p,q,it,c=get('B',name(s,'V'),slot)
    h=p[:,1].copy()
    # Correct only common pelvic impulses, locking impact and both boundaries.
    times=np.arange(len(t))
    peaks=1000*norm(np.diff(h,n=3,axis=0))
    gate=gauss(np.pad((peaks>10.).astype(float),(1,2)),2.5)*5
    locked=ease((np.minimum(times,times[-1]-times)-2)/4)
    if c['event']:locked*=ease((abs(times-c['event']['tick'])-2)/5)
    fix=(gauss(h,1.25,axis=0,mode='nearest')-h)*locked[:,None]*np.minimum(1,gate[:,None])
    fix*=np.minimum(1,.006/np.maximum(norm(fix),1e-9))[:,None]
    fix[:,1]=np.maximum(fix[:,1],-np.maximum(0,floor(q,p)-.0005))
    if slot.startswith('atk_flurry'):fix[:]=0
    h+=fix
    p=fk(q,h)
    if slot in ['run','adv_walk','adv_sneak']:
        # V stores treadmill loops. Integrate the translating support instead
        # of treating repeated in-place steps as metre-long loaded slides.
        vals=[shoes(p,q,j) for j in [9,32]]
        weight=np.array([np.exp(-np.maximum(y[:-1],0)/.009) for y,_ in vals])
        steps=np.stack([v[:,2] for _,v in vals])
        stride=-np.sum(steps*weight,axis=0)/np.maximum(1e-9,weight.sum(0))
        stride=gauss(np.maximum(0,stride),3,mode='wrap')
        walk=np.r_[0,np.cumsum(stride)]
        h[:,2]+=walk;fix[:,2]+=walk;p=fk(q,h)
        c['delta'][2]+=float(walk[-1]);c['travel']+=float(walk[-1])
    support(q,h)
    for k,v in it.items():
        if not v[:,7].any():continue
        sign=side(k);j=14 if sign==1 else 37
        if dagger(k):
            original=q[:,j-2:j].copy()
            swivel(q,p,j-2,v[:,:3]+fix-mul(q[:,j],seat(sign,k)))
            # Filter only the correction, not the original angular velocity.
            diff=quat(q[:,j-2:j]@transpose(original))
            q[:,j-2:j]=matrix(gauss(diff,1.7,axis=0,mode='nearest'))@original
            digits_w(q,j,sign,np.array(c['turns'][k]))
        temper(q,j)
        v[:,:3]=fk(q,h)[:,j]+mul(q[:,j],seat(sign,k))
        if dagger(k) and slot=='run' and s=='dagger_wand_1h':
            # Counter the linear tool track's chord error under the fastest
            # wrist turns. Split the error between adjacent contact keys.
            l=quat(unpack_q(q))
            midway=world(matrix(l[:-1]+l[1:]))
            center=fk(midway,(h[:-1]+h[1:])/2)[:,j]+mul(midway[:,j],seat(sign,k))
            miss=center-(v[1:,:3]+v[:-1,:3])/2
            correction=gauss(np.vstack([miss,miss[-1]]),1.25,axis=0)
            correction*=ease((np.minimum(times,times[-1]-times)-2)/6)[:,None]
            v[:,:3]+=correction*np.minimum(.25,.00028/np.maximum(norm(correction),1e-9))[:,None]
    if c['event']:
        e=c['event'];k=e['key'];v=it[k]
        tip=v[:,:3]+length(k)*matrix(v[:,3:7])[:,:,1]
        if c['route'].startswith('atk_roll') and e['tick']<len(t)*.35:
            idx=np.arange(len(t));speed=norm(np.gradient(tip,axis=0))*120
            scores=tip[:,2]-h[:,2]-.38*abs(tip[:,0]-h[:,0])+.025*speed
            e['previousTick']=e['tick']
            e['tick']=int(np.argmax(np.where((idx>len(t)*.59)&(idx<len(t)*.73),scores,-100)))
            e['at']=float(t[e['tick']])
        e.update(base=v[:,:3].tolist(),trajectory=tip.tolist(),reach=float(tip[e['tick'],2]))
    c['hips']=h.tolist()
    c.update(note=c['id']+' · V → W')
    return t,h,q,it,c
if __name__=='__main__':
    s=sys.argv[1];capture(s)
    for a in load(pathq(s,'V'))['animations']:
        t,h,q,it,c=refine(s,a['name'])
        assert np.isfinite(q).all()
    print(s,'ok')


