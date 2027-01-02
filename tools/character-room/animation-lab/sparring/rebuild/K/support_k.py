"""Target only four loaded transitions with both half intervals and J's exact mask."""
from common_k import *
from scipy.ndimage import distance_transform_edt
from roll_j import weighted_plant,excursion,travel
def plant(x,ref,p,j,fixed,stiffness,cap):
    if j==9 and len(p)==72 and ref[1][126]:
        # Span one extra half interval at release so the ankle can rise
        # after the old support ends without extending the knee.
        v,m,ix,gap=ref
        m=m.copy();m[127]=True
        ref=(v,m,ix,gap)
    delta=weighted_plant(ref,fixed,cap,stiffness)
    y=copy7(x);q=y[1]
    hip=p[:,j-2];tip=p[:,j]
    chord=tip-hip
    # Near full extension a millimetre of axial error can flip the knee.
    # Preserve the hip-ankle span and match the horizontal contact first.
    v=chord+delta
    updated=-np.sqrt(np.maximum(.0001,dot(chord,chord)-v[:,0]**2-v[:,2]**2))
    gap=ref[-1][::2]
    gain=quint((norm(chord)-.646)/.049)
    delta[:,1]=(updated-chord[:,1])*gain
    goal=tip+delta
    hint=hip+mul(aim(tip-hip,goal-hip),p[:,j-1]-hip)
    leg(q,j-2,hip,goal,hint)
    frozen=fixed|(norm(delta)<1e-7)
    q[frozen,j-2:j]=x[1][frozen,j-2:j]
    return y

def feet_fix(w,x,k,locks):
    p=points(x);old=footprint(*dense(x)[:2])
    i=0 if w.family=='scythe' else 1
    j=feet[i];base=excursion(p,j);ref=old[i]
    def measure_support(z):
        f=footprint(*dense(z)[:2])
        q=slip(f,old)
        return f,max(max(b['fixedMm'],b['actualMm']) for b in q.values()),max(b['peakMm'] for b in q.values())
    _,a,peak=measure_support(x)
    best=a;y=x;record=[]
    for anchor in ([None,63,62,61,64] if i==0 else [None,51,50]):
      fixed=locks.copy()
      if anchor:fixed[anchor]=True
      for stiffness in (.006,.018,.045,.13,.38,.0009):
        cand=plant(x,ref,p,j,fixed,stiffness,.065)
        f,b,v=measure_support(cand)
        dist=norm(points(cand)[:,j]-p[:,j])
        change=excursion(points(cand),j)-base
        _,_,_,gap=f[i]
        lost=np.count_nonzero(ref[1]&~f[i][1])
        record.append([anchor or -1,stiffness,b,v,dist.max()*1e3,change.tolist(),int(lost)])
        if v>peak+.0001 or b>=best-.0005 or lost:continue
        if dist.max()>.009 or gap.min()<min(-.0001,ref[3].min()-.00003):continue
        if (change>[1.8,1.5,1.6]).any() or collisions(w,cand):continue
        y=cand;best=b
    if k=='link_roll_right__rise':
        # Retain the last loaded half step without moving the knee out of plane.
        from release_k import flex
        z=flex(y,.00085)
        f,b,v=measure_support(z)
        if b<best and v<=peak and not np.any(f[i][1]!=ref[1]) and not collisions(w,z):
            record.append(['toe release',.00085,b,v])
            y=z
    return y,record


def refit_support(w,x,y,k,e,locks):
    """Avoid transferring a pelvis fix into even a small drift on a planted shoe."""
    shift=norm(y[0]-x[0])>1e-8
    if not shift.any():return y,[]
    orig=footprint(*dense(x)[:2]);base=slip(orig,orig)
    old=max(s['actualMm'] for s in base.values())
    g=footprint(*dense(y)[:2])
    report=slip(g,orig)
    if max(max(z['actualMm'],z['fixedMm']) for z in report.values())<=old+.0001:return y,[]
    freeze=locks.copy()
    for t in beats(e):freeze[max(0,t-8):t+9]=True
    p=points(y)
    idx=max(range(2),key=lambda i:list(report.values())[i]['actualMm'])
    j=feet[idx];guide=g[idx]
    sy=list(report.values())[idx]
    best=None
    for radius in ((2,7,16,36) if w.family=='hammer' else (2,7,16)):
        free=distance_transform_edt(~shift)<=radius
        fixed=freeze|~free
        for stiffness in (.16,.025,.005,.7):
            for cap in (.00045,.0012):
                z=plant(y,guide,p,j,fixed,stiffness,cap)
                a=points(z)
                change=norm(a[:,j]-p[:,j]).max()*1e3
                knee=norm(a[:,j-1]-p[:,j-1]).max()*1e3
                if change>1.45 or knee>2.8:continue
                cur=footprint(*dense(z)[:2])
                if np.any(cur[idx][1]!=guide[1]) or cur[idx][-1].min()<min(.0001,guide[-1].min()-.00002):continue
                now=slip(cur,orig)
                if list(now.values())[idx]['peakMm']>max(sy['peakMm'],list(base.values())[idx]['peakMm'])+.0001:continue
                travel=max(max(s['actualMm'],s['fixedMm']) for s in now.values())
                if travel>=old-.0007:continue
                # When multiple sole vertices are tied, packing local transforms
                # can change which one is lowest. Check both contact definitions.
                if w.family=='hammer':
                    preview=stored_support(w,k,x,z)
                    packed=slip(preview,orig)
                    if np.any(preview[idx][1]!=guide[1]):continue
                    travel=max(max(s['actualMm'],s['fixedMm']) for s in packed.values())
                    if travel>=old-.001:continue
                jerk=norm(np.diff((a-p)[:,j-1:j+1],axis=0,n=3)).max()*1000
                score=change+knee*.5+jerk*2
                if (best is None or score<best[0]) and not collisions(w,z):
                    best=score,z,['plant',idx,radius,stiffness,cap,travel,change,knee,jerk]
        if best and best[0]<.6:break
    if best:return best[1],[best[2]]
    return mid_stance(w,x,y,orig,g,freeze,shift,idx,old)

def mid_stance(w,x,y,orig,g,freeze,shift,idx,old):
    # The two half-key errors can cancel at both native endpoints. Estimate
    # the derivative of each interval by perturbing alternating knee planes.
    from scipy.ndimage import gaussian_filter1d
    j=feet[idx];p=points(y);n=len(p);phase=np.arange(n)%2
    v,m,ix,_=g[idx]
    base=norm(slips(v,ix))*m*1000
    radius=distance_transform_edt(~shift)
    def apply(d):
        z=copy7(y)
        r=R.from_rotvec(unit(p[:,j]-p[:,j-2])*d[:,None]).as_matrix()
        for node in [j-2,j-1]:z[1][:,node]=r@y[1][:,node]
        return z
    grad=np.zeros(n)
    for parity in [0,1]:
        z=apply((phase==parity)*.00025)
        f=footprint(*dense(z)[:2])[idx]
        delta=(norm(slips(f[0],ix))*m*1000-base).reshape(-1,2).sum(1)
        grad+=(phase==parity)*(np.r_[delta,0]+np.r_[0,delta])
    for width in (3.,1.7,1.):
        d=-gaussian_filter1d(grad*(radius<=6),width)*quint((14-radius)/6)
        d[freeze]=0
        d/=max(np.abs(d).max(),1e-12)
        d=gaussian_filter1d(np.tanh(d*4),1.25)
        d[freeze|(radius>14)]=0
        for deg in (.08,.18,.35,.49,.67,.85):
            z=apply(d*np.deg2rad(deg))
            h=footprint(*dense(z)[:2]);a=slip(h,orig)
            t=max(max(u['actualMm'],u['fixedMm']) for u in a.values())
            if t>old-.001 or np.any(h[idx][1]!=m):continue
            if list(a.values())[idx]['peakMm']>base.max()+.0002:continue
            if h[idx][-1].min()<min(.0001,g[idx][-1].min()-.00003):continue
            q=points(z)-p
            assert norm(q[:,j]).max()<1e-7
            if norm(q[:,j-1]).max()>.0048 or collisions(w,z):continue
            return z,[['knee plane',width,deg,t,norm(q[:,j-1]).max()*1000]]
    return y,[]


def stored_support(w,k,x,y):
    """Score the same float32 local rotations and unchanged channels as binary_patch."""
    from readback import filedata, PARENTS
    doc,buf,off=filedata('B',w.name)
    anim=next(c for c in doc['animations'] if c['name']==k)
    def source(c):
        idx=anim['samplers'][c['sampler']]['output']
        a=doc['accessors'][idx];v=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(buf,'<f4',v['byteLength']//4,off+v['byteOffset']).reshape(a['count'],-1).astype(float)
    edit=np.logical_or.reduce([np.max(abs(u-v).reshape(size(x),-1),axis=1)>1e-10 for u,v in zip(x,y)])
    def packed(a,b):
        if abs(a-b).max()<=1.25e-7:return a
        a[edit]=b[edit].astype('<f4')
        return a
    z=copy7(y);q=z[1];local={}
    for c in anim['channels']:
        j=c['target']['node'];mode=c['target']['path']
        if j==1 and mode=='translation':z[0][:]=packed(source(c),y[0])
        if 0<j<=max(feet)+1 and mode=='rotation':
            v=quat(transpose(y[1][:,PARENTS[j]])@y[1][:,j]);a=source(c)
            v*=np.where(dot(v,a)<0,-1.,1.)[:,None]
            local[j]=matrix(packed(a,v))
    for j in sorted(local):q[:,j]=q[:,PARENTS[j]]@local[j]
    return footprint(*dense(z)[:2])

