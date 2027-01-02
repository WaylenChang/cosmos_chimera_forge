"""Only non-impact spikes can be edited. Fit a short interval with fixed tangents."""
from common_k import *
from scipy.linalg import solve
from scipy.ndimage import distance_transform_edt
from support_k import feet_fix

def held(w,k,e,locked):
    frozen=locked.copy()
    for t in beats(e):frozen[max(0,t-8):t+9]=True
    if e['route']=='def_parry':frozen[:]=True
    return frozen

def cost(x,valid):
    a=spikes(x).max(1)
    return np.linalg.norm(np.maximum(a[valid]-8,0),ord=2)+.4*a[valid].max(initial=0)

def d3fit(v,free,strength):
    # Penalize local changes of acceleration with exact values outside the
    # window. Include differences that straddle a locked cut in the fit.
    ids=np.flatnonzero(free);n=len(v)
    b=np.unique((ids[:,None]-np.arange(4)).ravel())
    b=b[(b>=0)&(b<n-3)]
    A=np.zeros((len(b),n))
    A[np.arange(len(b))[:,None],b[:,None]+np.arange(4)]=[-1,3,-3,1]
    B=A[:,ids];M=B.T@B+np.eye(len(ids))/strength
    diff=np.zeros_like(v)
    diff[ids]=solve(M,-B.T@(A@v),assume_a='pos')
    return diff

def legs(x,y,dx):
    p=points(x)
    for j in feet:
        # Keep shoe FK in world space. In flight the leg rides with the hips.
        base=p[:,j-2]+dx
        gap=shoe(p,x[1],j)[:,:,1].min(1)
        tip=p[:,j];goal=tip+quint((gap-.017)/.055)[:,None]*dx
        hint=base+mul(aim(tip-p[:,j-2],goal-base),p[:,j-1]-p[:,j-2])
        leg(y[1],j-2,base,goal,hint)
        keep=(norm(dx)<1e-9)|(gap>.072)
        y[1][keep,j-2:j]=x[1][keep,j-2:j]

def rootfit(w,x,p,mask,strength):
    from scipy.optimize import lsq_linear
    d=d3fit(x[0],mask,strength)
    # Solve height under actual shoe reach and prop floor bounds. A single
    # clamped leg at takeoff would turn vertical motion into horizontal drift.
    ids=np.flatnonzero(mask);n=len(mask)
    D=np.diff(np.eye(n),n=3,axis=0)
    A=np.vstack([D[:,ids],np.eye(len(ids))/np.sqrt(strength)])
    b=np.r_[-D@x[0][:,1],np.zeros(len(ids))]
    low=np.minimum(.00068-w.floor(x),-1e-8)
    high=np.full(n,.021)
    for j in feet:
        chord=p[:,j-2]-p[:,j]
        maxlen=np.maximum(norm(chord),.71072)
        flex=np.sqrt(np.maximum(.0001,maxlen**2-dot((chord+d)*Z,(chord+d)*Z)))-chord[:,1]
        high=np.minimum(high,flex)
    high=np.maximum(high,low+1e-8)
    d[ids,1]=lsq_linear(A,b,bounds=(low[ids],high[ids]),method='bvls',tol=1e-11).x
    return d

def candidate(w,x,mask,strength,mode):
    p=points(x);y=copy7(x);q=y[1]
    if mode=='hip':
        d=rootfit(w,x,p,mask,strength)
        y[0][:]+=d;y[2][:]+=d
        if norm(d).max()>.016:return None
        legs(x,y,d)
    elif mode=='plane':
        # Reorient the elbow plane about a fixed shoulder-wrist chord.
        for j,s in HANDS:
            u=unit(p[:,j]-p[:,j-2])
            mid=p[:,j-1];shift=d3fit(mid,mask,strength)
            a=project(mid-p[:,j-2],u);b=project(mid+shift-p[:,j-2],u)
            bend(y,j,np.arctan2(dot(u,np.cross(a,b)),dot(a,b)))
    else:
        j0=36 if mode=='elbow' else 37
        driver=p[:,j0] if mode!='grip' else p[:,[14,37]].mean(1)
        d=d3fit(driver,mask,strength)
        floor=w.floor(x)
        if w.spin and min(floor+d[:,1])<.0005:
            from scipy.optimize import lsq_linear
            ids=np.flatnonzero(mask)
            D=np.diff(np.eye(len(mask)),n=3,axis=0)
            A=np.vstack([D[:,ids],np.eye(len(ids))/np.sqrt(strength)])
            rhs=np.r_[-D@driver[:,1],np.zeros(len(ids))]
            d[ids,1]=lsq_linear(A,rhs,bounds=(np.minimum(.00065-floor[ids],0),.015),method='bvls',tol=1e-11).x
        if norm(d).max()>.013:return None
        y[2][:]+=d
        for j,s in HANDS:
            end=p[:,j]+d
            if norm(end-p[:,j-2])[mask].max()>.46297:return None
            restore_bend(q,p,j,s,end,0,None,p)
    for a,b in zip(y,x):a[~mask]=b[~mask]
    return y

def same_support(y,f):
    g=footprint(*dense(y)[:2])
    for j,(old,cur) in enumerate(zip(f,g)):
        if cur[3].min()<min(-.00018,old[3].min()-.00002):return False
    for name,info in slip(g,f).items():
        if max(info['actualMm'],info['fixedMm'])>slip(f,f)[name]['actualMm']+.125:return False
    return True

def repair(w,x,e,k,locked):
    fixed=held(w,k,e,locked);n=size(x)
    valid=np.array([not fixed[i:i+4].all() for i in range(n-3)])
    a=spikes(x).max(1);hits=np.flatnonzero((a>14)&valid)+1
    if not len(hits):return x,[]
    # For mixed cases protect all actual strikes and independently repair recovery.
    p=points(x);h=norm(np.diff(x[0],axis=0,n=3))*1000
    torso=hits[h[hits-1]>7];upper=hits[h[hits-1]<=7]
    y=x;log=[];f=footprint(*dense(x)[:2])
    start,_=measure(w,x,e)
    for points_of_interest,modes in [(torso,['hip']),(upper,['plane','grip','wrist','elbow']),(hits,['plane','grip'])]:
        if not len(points_of_interest) or spikes(y).max(1)[valid].max(initial=0)<10.5:continue
        mask=~fixed&(abs(np.arange(n)[:,None]-points_of_interest[None]).min(1)<=8)
        if not mask.any():continue
        current=cost(y,valid);best=current;winner=y;choice=None
        for mode in modes:
            for power in (1.3,.38,4.,.09,.025):
                z=candidate(w,y,mask,power,mode)
                if z is None:continue
                loss=cost(z,valid)
                if loss>=best-.045:continue
                if high(z)>high(x)+.018:continue
                if w.floor(z).min()<min(.0001,w.floor(x).min()-.00002):continue
                if norm(w.tip(z)-w.tip(x)).max()>.015:continue
                if mode=='hip' and not same_support(z,f):
                    if w.family!='staff' or e['route']!='atk_jump_left':continue
                    # Preserve the push-off after distributing the lift.
                    from support_k import plant
                    contact=footprint(*dense(z)[:2])[0]
                    keep=fixed|(~mask)
                    for smoothness in (.04,.15,.005):
                        u=plant(z,contact,points(z),9,keep,smoothness,.004)
                        if same_support(u,f) and norm(points(u)[:,9]-points(z)[:,9]).max()<.003:
                            z=u;break
                    else:continue
                stat,_=measure(w,z,e)
                if stat['crossings'] or stat['floorMm']<min(.13,start['floorMm']-.018):continue
                if stat['step']>start['step']+.38 or stat['elbow']>start['elbow']+2.2:continue
                if stat['tipStep']>start['tipStep']+.09 or stat['halfGripMm']>start['halfGripMm']+.035:continue
                if stat['nativeGripMm']>start['nativeGripMm']+.004:continue
                if stat['bodyStep']>start['bodyStep']+.06:continue
                if e['event'] and stat['angle']<start['angle']-.02:continue
                best=loss;winner=z;choice=[mode,power,float(loss)]
                if best<4.1:break
            if best<4.1:break
        if choice:y=winner;log.append(choice)
    if w.family=='hammer' and e['route']=='atk_roll_left':
        # Isolate the open recovery from the guarded full-speed impact.
        z=copy7(y)
        smooth_arms(w,part(z,slice(248,294)),.95)
        b,_=measure(w,z,e)
        if (not b['crossings'] and b['floorMm']>.1 and high(z)<high(y)
            and b['step']<start['step']+.2 and b['halfGripMm']<start['halfGripMm']+.04
            and norm(w.tip(z)-w.tip(y)).max()<.0055 and cost(z,valid)<cost(y,valid)):
            y=z;log.append(['paired grips',.95,'recovery'])
        for m in ('grip','wrist','elbow'):
            mask=(np.arange(n)>248)&(np.arange(n)<294)&~fixed
            z=candidate(w,y,mask,.25,m)
            if z is None or high(z)>high(y)+.01:continue
            b,_=measure(w,z,e)
            if b['crossings'] or b['floorMm']<.08 or b['step']>start['step']+.35:continue
            if b['halfGripMm']>start['halfGripMm']+.08:continue
            if cost(z,valid)<cost(y,valid)-.1:
                y=z;log.append([m,.25,'recovery']);break
    return y,log

