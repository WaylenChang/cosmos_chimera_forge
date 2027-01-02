"""Dimensioned load estimates and contact-aware transfer timing at 120 Hz."""
from stroke import *
from functools import lru_cache

def load_profile(items):
    # Approximate moments about the grip normalized to a one-hand sword.
    # A uniform blade uses m L^2 / 3. The axe places most mass near the head.
    k=next(iter(items))
    if dagger(k):return .34*.56**2/3/.51
    if 'axe' in k:return (1.24*.702**2+.42*.80**2/3)/.51
    return 1.13*1.167**2/3/.51

def timing(A,B,d,r,mode,span):
    a,b=A[3],B[3]
    inertia=load_profile(A[2])
    if span==10:return d,r,14
    if mode=='queue':
        last=max([a['event'].get('tick',0),*a['event'].get('accents',{}).values()])
        if a['stroke'] in ('forward','reverse'):d=last+13
        if a['stroke']=='cut':d=last+18
        if a['event'] and 'flurry' not in a['route']:
            # Leave high angular-speed hits only after the working edge clears.
            # Use the real support and arm speeds to choose a braking window.
            d=min(d,a['frames']-4)
            candidates=np.arange(d,min(a['frames']-2,d+int(9+inertia*11)))
            hands=A[4][:,[14,37]]
            v=norm(hands[candidates]-hands[candidates-1]).max(1)
            angle=2*np.arccos(np.clip(abs(dot(A[5][candidates][:,[14,37]],A[5][candidates-1][:,[14,37]])),0,1)).max(1)
            score=v+.006*inertia*angle+.001*(candidates-d)
            if a['stroke'] in ['forward','reverse']:score[candidates>last+20]+=1
            d=int(candidates[score.argmin()])
        if b['stroke'] in ('forward','reverse') and not any(m in b['route'] for m in ['roll','jump','dash','sneak']):
            r=b['event']['tick']-(23 if b['stroke']=='forward' else 30)
        if b['stroke']=='cut' and b['route']=='atk_front':r=b['event']['tick']-32
    # Allow a larger rotation more time to brake. Reverse a heavy blade later.
    index=[1,3,12,13,14,35,36,37]
    theta=2*np.arccos(np.clip(abs(dot(A[5][d,index],B[5][r,index])),0,1))
    dist=norm(A[4][d,[14,37]]-A[0][d]-B[4][r,[14,37]]+B[0][r]).max()
    ticks=22+theta.max()*6+dist*12+inertia*8
    if mode!='queue':ticks*=.78
    if any(abs(a['turns'][k][d]-b['turns'][k][r])>.48 for k in A[2]):ticks=max(ticks,44)
    return d,r,max(span,int(np.ceil(ticks)))

def carry_velocity(h,l,A,B,d,r,u,span,inertia,origin,delta):
    # Trunk leads, then upper arm, forearm and tool. Delay depends on I.
    # Warping the middle of the path leaves both endpoint clocks untouched.
    lag=np.zeros(N)
    for j in [12,35]:
        lag[j:j+3]=np.array([.4,1,1.6])*(1+inertia)
        lag[j+3:j+18]=lag[j+2]
    i=np.arange(len(u))[:,None]-2*lag*(np.sin(np.pi*u[:,None])**2)
    v=quat(l)
    before=np.floor(i).astype(int).clip(0,len(u)-2)
    l=matrix(mix(v[before,np.arange(N)],v[before+1,np.arange(N)],i-before))
    return h,l

def compression(h,pa,pb,d,r,u,span,inertia,carrying):
    # Loaded knee flexion while the support exchanges. Ballistic displacement
    # between two unsupported heights follows the time of flight.
    height=min(pa[d,9,1],pa[d,32,1],pb[r,9,1],pb[r,32,1])
    if height>.29:
        h[:,1]+=.5*9.81*(span/120)**2*u*(1-u)
    elif carrying:
        impact=max(0,pa[max(0,d-3),1,1]-pa[d,1,1])
        h[:,1]-=(.009+.011*inertia+min(impact,.032))*np.sin(np.pi*u)**2

def join_tangents(h,q,A,B,d,r,origin,delta):
    l=unpack_q(q)
    if len(q)<=29:
        # Avoid a midair brake. Interpolate the two constant spin extensions
        # on one quaternion branch throughout the short rotating transition.
        steps=np.arange(len(h))*.5
        sides=[]
        for take,key,step,off in [(A,d,1,-origin),(B,r,-1,delta)]:
            hip,rot=take[:2]
            omega=R.from_matrix(matrix(rot[key])@transpose(matrix(rot[key-step]))).as_rotvec()
            z=steps if step>0 else steps[::-1]
            m=R.from_rotvec((z[:,None,None]*omega).reshape(-1,3)).as_matrix().reshape(len(h),N,3,3)@matrix(rot[key])
            sides.append((quat(m),hip[key]+off+z[:,None]*(hip[key]-hip[key-step])))
        (left,x),(right,y)=sides
        mid=len(h)//2
        right*=np.where(dot(left[mid],right[mid])[:,None]<0,-1,1)
        f=smoothstep(steps/steps[-1])
        return mix(x,y,f),world(matrix(mix(left,right,f)))
    count=min(len(q)//2,24)
    t=np.arange(count)/2
    # Continue the incoming local angular velocities with finite torque.
    # Match the adjacent 120 Hz step exactly, tapering toward the support solve.
    for take,key,step,pos,off in [(A,d,1,slice(0,count),-origin),(B,r,-1,slice(-1,-count-1,-1),delta)]:
        hip,rot=take[:2]
        omega=R.from_matrix(matrix(rot[key])@transpose(matrix(rot[key-step]))).as_rotvec()
        v=hip[key]-hip[key-step]
        phase=1+6*np.tanh((t-1)/6)
        phase[t<=1]=t[t<=1]
        target=R.from_rotvec((phase[:,None,None]*omega).reshape(-1,3)).as_matrix().reshape(count,N,3,3)@matrix(rot[key])
        f=1-smoothstep((t-1)/(t[-1]-1))
        src=quat(l[pos]);dst=quat(target)
        dst*=np.where(dot(src[0],dst[0])[:,None]<0,-1,1)
        l[pos]=matrix(mix(src,dst,f))
        h[pos]=mix(h[pos],hip[key]+off+phase[:,None]*v,f)
    return h,world(l)

def regain_support(q,h,lead):
    # Anchor the loaded material point, even when the witness rolls from
    # heel to toe. Preserve velocity at the seam and lift the passing foot
    # if the two locked endpoints require distinct footprints.
    frame=np.arange(len(q))
    envelope=smoothstep((np.minimum(frame,frame[-1]-frame)-2)/10)
    for j in [lead,41-lead]:
        for iteration in range(2):
            p=fk(q,h)
            low,v=shoes(p,q,j)
            adjust=np.zeros_like(h)
            for a,b in np.flatnonzero(np.diff(np.r_[False,low<.016,False])).reshape(-1,2):
                if b-a<4:continue
                z=np.cumsum(np.vstack([np.zeros(3),v[a:b-1]]),axis=0)*[1,0,1]
                ref=z[0] if a<4 else z[-1] if b>len(q)-4 else np.median(z,axis=0)
                diff=ref-z
                if a<4 and b>len(q)-4:
                    if j!=lead and norm(z[-1])>.03:
                        f=np.linspace(0,1,len(z))
                        diff+=smoothstep((f-.23)/.54)[:,None]*z[-1]
                        if not iteration:diff[:,1]=.045*np.sin(np.pi*f)**2
                    else:diff+=np.linspace(0,1,len(z))[:,None]*z[-1]
                adjust[a:b]=diff*np.minimum(1,.054/np.maximum(norm(diff),1e-6))[:,None]
                for ix in range(1,10):
                    if a>=ix and low[a-ix]>.016:adjust[a-ix]+=adjust[a]*(1-ix/10)
                    if b+ix<=len(q) and low[b+ix-1]>.016:adjust[b+ix-1]+=adjust[b-1]*(1-ix/10)
            if not adjust.any():break
            goal=p[:,j]+gauss(adjust,2.4,axis=0)*envelope[:,None]
            saved=q[:,j-2:j].copy()
            swivel(q,p,j-2,goal)
            q[envelope==0,j-2:j]=saved[envelope==0]
