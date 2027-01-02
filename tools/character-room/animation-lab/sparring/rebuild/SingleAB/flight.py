"""A supported lateral launch and a checked exit from a horizontal spin."""
from movement import *
from scipy.interpolate import CubicHermiteSpline

def curve(t,knots):
    x,y,d=np.array(knots).T
    return CubicHermiteSpline(x,y,d)(t.clip(x[0],x[-1]))
from inertia import sampled
@lru_cache(None)
def correction():
    t,h,q,it,c=load_aa('dual','atk_flurry_loop')
    flight('atk_flurry_loop',q,h,it,c,True)
    mount(q,h,it,c)
    I,L=sampled(fk(q,h),it)
    target=np.sum(L/I)/np.sum(1/I)
    delta=np.r_[0,np.cumsum((target-L)/I/120)]
    return np.degrees(delta)
@lru_cache(None)
def shoulder_seam(j):
    _,_,q,_,_=load_aa('dual','atk_flurry_loop')
    a=unpack_q(q)[:,j]
    r=R.from_matrix(a[[62,63,1,2]]@a[0].T).as_rotvec()
    # Remove the cusp in the circular sample without changing its tangent.
    return (r[1]+r[2]-.25*(r[0]+r[3]))*.3

def flight(slot,q,h,it,c,raw=False):
    start=slot.endswith('start');loop=slot.endswith('loop')
    t=np.arange(len(h),dtype=float);u=t-(132 if start else 0)
    phi=u*np.pi/32
    ref=q.copy();h0=h.copy();before=fk(q,h)
    old=deepcopy(it);mount(ref,h,old,c)
    com=barycenter(before,old)
    if start:
        # Preload on the left skate, carry the sternum across it, then
        # let the pelvis and trailing foot follow through the release.
        gate=smoothstep((t-7)/17)*(1-smoothstep((t-98)/9))
        tilt=90*smoothstep((t-13)/34)
        yaw=curve(t,[(7,0,0),(30,-58,0),(47,-37,2.55),(68,0,1.4),(85,23,1.5),(95,53,5.35),(98,73.38,8.18),(107,143,4.5)])
        split=17*peak(t,12,46,72)
        lag=14*peak(t,21,39,63)-7*peak(t,53,66,90)
        legs=smoothstep((t-46)/26)
    elif not loop:
        # Unfold while the centre is still high. Open the free side and
        # let the supporting leg take the load before the second foot.
        gate=smoothstep((t-3)/11)*(1-smoothstep((t-31)/13))
        tilt=90*(1-smoothstep((t-10)/35))
        yaw=curve(t,[(0,-90,8),(10,-30,3.5),(19,-8,1.65),(32,7,.7),(49,16,.55)])
        split=-16*peak(t,7,24,42)
        lag=-9*peak(t,5,24,45)
        legs=1-smoothstep((t-16)/25)
    if not loop:
        chest=spin(0,0,-tilt)@spin(0,yaw,0)
        hip=spin(0,0,-tilt+split)@spin(0,yaw+lag,0)
        ident=np.broadcast_to(np.eye(3),hip.shape)
        ca=blend(ident,chest@transpose(ref[:,4]),gate)
        ha=blend(ident,hip@transpose(ref[:,1]),gate)
        for a,b,f in [(1,2,0),(2,3,.35),(3,4,.68),(4,7,1),(11,30,1),(34,N,1)]:
            rotate(q,a,b,blend(ha,ca,np.full(len(t),f)))
        for j in (7,30):
            rotate(q,j,j+4,blend(ident,ha,legs))
        if start:
            # The airborne legs gather after the loaded boot rolls off.
            h[:,0]-=.116*peak(t,11,47,84)
            h[:,1]-=.033*peak(t,9,31,46)
            h[:,2]+=.029*peak(t,18,47,70)
        # Keep the combined centre moving through the release or catch.
        temp=deepcopy(it);mount(q,h,temp,c)
        delta=com-barycenter(fk(q,h),temp)
        h+=delta*legs[:,None]
        grounded=1-legs
        feet={j:mix(fk(q,h)[:,j],before[:,j],grounded) for j in (9,32)}
        if start:
            # Unload the outside boot before the inside edge pushes off.
            feet[32][:,1]+=.159*peak(t,23,49,70)
            feet[32][:,2]+=.119*peak(t,23,49,70)
        oldq=q.copy();hh=h.copy()
        reach(q,h,feet)
        h[legs==1]=hh[legs==1]
        for j in (7,30):q[legs==1,j:j+2]=oldq[legs==1,j:j+2]
    # Transfer the hip lead through lumbar and thoracic segments. During
    # the turn the shoulders and hips counter-rotate about the same axis.
    w=np.ones_like(t) if loop else smoothstep((t-72)/30) if start else 1-smoothstep((t-3)/21)
    phi2=2*phi
    drive=w*(12*np.cos(phi2-.32)+6*np.sin(phi2))
    release=w*(3.2*np.sin(phi2)-1.3*np.sin(2*phi2))
    for a,b,f in [(1,2,0),(2,3,.37),(3,4,.74),(4,7,1),(11,30,1),(34,N,1),(7,11,0),(30,34,0)]:
        rotate(q,a,b,spin((1-f)*drive+release,0,0))
    # Stagger the free leg and fold the heels during each pull-in.
    for j,d in [(7,1),(30,-1)]:
        leg=q[:,j].copy()
        bend_knee=w*(12+10*np.cos(phi2-.23)+4*d*np.sin(phi))
        rotate(q,j,j+4,leg@spin(-.48*bend_knee,0,d*3*w)@transpose(leg))
        shin=q[:,j+1].copy()
        rotate(q,j+1,j+4,shin@spin(bend_knee,0,0)@transpose(shin))
    # A shoulder-led pass preserves the weapon velocity as the
    # legs and waist share the rest of the angular momentum.
    cut=(1+.14*np.cos(phi))*w*(17*np.sin(phi2)+10.5*np.sin(2*phi2))
    for j in (12,35):rotate(q,j,j+18,spin(cut,0,0))
    radius=np.minimum(u%64,64-u%64)
    for j in (12,13,35,36):
        turn=R.from_rotvec((w*np.exp(-radius**2/.94))[:,None]*shoulder_seam(j)).as_matrix()
        parent=q[:,j-1]
        rotate(q,j,30 if j<30 else N,parent@turn@transpose(parent))
    if not raw:
        angle=correction()[u.astype(int)%64]
        rotate(q,1,N,spin(w*angle,0,0))
    temp=deepcopy(it);mount(q,h,temp,c)
    h+=w[:,None]*(com-barycenter(fk(q,h),temp))
    if start:
        # A single rising parabola follows the push. Its apex and
        # horizontal tangent must also accept any number of repeated turns.
        tau=(t-132)/120
        y=2.251-2.96*tau**2
        z=.96+1.6875*tau
        j=49;v=-5.92*tau[j]/120
        startY=curve(t,[(28,.656,-.006),(36,.60,0),(j,y[j],v)])
        y=np.where(t<j,startY,y)
        z=np.where(t<j,curve(t,[(23,-.08,-.003),(39,-.224,-.004),(j,z[j],1.6875/120)]),z)
        temp=deepcopy(it);mount(q,h,temp,c)
        now=barycenter(fk(q,h),temp)
        # Take off along the line of advance and retain lateral momentum.
        z+=.205*(1-smoothstep((t-50)/80))
        g=smoothstep((t-29)/10)
        delta=np.c_[0*t,y-now[:,1],(z-now[:,2])*smoothstep((t-34)/25)]
        support=fk(q,h)
        h+=g[:,None]*delta
        hold=1-smoothstep((t-45)/12)
        feet={j:mix(fk(q,h)[:,j],support[:,j],hold) for j in [9,32]}
        # Roll off the loaded boot only once the upward impulse is present.
        y0=shoes(fk(q,h),q,9)[0]
        feet[9][:,1]-=(feet[9][:,1]-fk(q,h)[:,9,1]+y0-.002)*peak(t,35,46,54)
        orig=q.copy();base=h.copy()
        reach(q,h,feet)
        idx=(t<30)|(t>57)
        h[idx]=base[idx];q[idx]=orig[idx]
        p=fk(q,h)
        for j in (9,32):
            target=p[:,j]+slip_correct(p,q,j)
            swivel(q,p,j-2,target)
            fixed=(t<=13)|(t>=57)
            q[fixed,j-2:j]=orig[fixed,j-2:j]
    if not start and not loop:
        # Keep the descending cut travelling while unfolding into the plant.
        open_side=peak(t,7,23,44)
        for j,d in [(12,1),(35,-1)]:
            rotate(q,j,j+18,spin(-d*17*open_side,27*d*open_side,-41*open_side))
        temp=deepcopy(it);mount(q,h,temp,c)
        now=barycenter(fk(q,h),temp)
        y=curve(t,[(0,2.251,0),(21,1.946,-.032),(40,1.19,-.044),(49,.81,-.032)])
        h[:,1]+=(y-now[:,1])*(1-smoothstep((t-33)/11))
        h[:,2]+=.041*peak(t,16,31,47)
