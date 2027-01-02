"""Body control over a rolling pair of blades with a moving long axis."""
from action_af import *
from wheel_ad import hinge
from inertia import sampled
from scipy.ndimage import gaussian_filter1d

def mass_center(q,h,it,c):
    tools=deepcopy(it); mount(q,h,tools,c)
    return barycenter(fk(q,h),tools)

def cone(a,delay=0):
    # The pole traces a closed nutating cone, never a random orientation
    # per frame. Vary the tilt while the torso moves through one orbit.
    phase=-a+delay+.37+.18*np.sin(a-.3)+.085*np.sin(2*a+.4)
    r=np.deg2rad(6.5+2.55*np.sin(a-.6)+1.25*np.sin(2*a+.7))
    return np.c_[np.cos(r),np.sin(r)*np.cos(phase),np.sin(r)*np.sin(phase)]

def about(frame,turn):
    return frame@turn@transpose(frame)

@lru_cache(None)
def shape():
    t,h,ref,it,c=load_ad('dual','atk_flurry_loop')
    a=np.arange(65)*np.pi/32
    q=ref.copy()
    p=fk(q,h)
    # The free leg reaches away from the center before the other leg
    # collects. Open the elbow across from the extending boot.
    for j,d in [(7,1),(30,-1)]:
        phase=a-.51+.105*d+.085*np.sin(2*a+.4)
        extension=40+39*d*np.cos(phase)+5*np.sin(2*phase)
        hinge(q,p,j,extension,.70)
        kick=spin(-12+16*d*np.cos(phase-.33),10*d*np.sin(phase-.21),-9*d+12*np.sin(phase+.12))
        rotate(q,j,j+4,about(ref[:,1],kick))
        rotate(q,j+2,j+4,about(q[:,j+2],spin(10*d*np.sin(a-.33),0,2.5*np.sin(2*a+.31))))
    for j,d in [(12,1),(35,-1)]:
        reach=10+18*d*np.cos(a+.3+.085*d)+(9.5+7.5*np.cos(a+.3) if d<0 else 0)
        hinge(q,p,j,reach,.73)
        steer=spin(13*d*np.sin(a-.7),4*np.cos(a),-9*np.sin(a-.26))
        rotate(q,j,j+18,about(ref[:,4],steer))
    # The belt lags the ribcage. Share the side flex across three joints.
    axis=ref[:,4,:,1]
    chest=aim(axis,cone(a))
    lower=aim(axis,cone(a,1.08))
    twist=spin(8*np.sin(a-.4),0,0)
    pelvis=lower@twist
    for j,k,w in [(1,2,0),(2,3,.31),(3,4,.66),(4,7,1),(7,11,0),(30,34,0),(11,12,1),(34,35,1)]:
        rotate(q,j,k,blend(pelvis,chest,np.full(len(a),w)))
    # Let the head spot the next sector before the chest reaches it.
    rotate(q,5,7,about(q[:,4],spin(-6*np.cos(a),12*np.sin(a+.7),6*np.cos(a-.2))))
    for j in (12,35):
        rotate(q,j,j+18,blend(np.broadcast_to(np.eye(3),chest.shape),chest,np.full(65,.4)))
        rotate(q,j,j+18,spin(-4.4*np.sin(2*a)-.55*np.sin(4*a),0,0))
        rotate(q,j+2,j+18,spin(5.6*np.sin(2*a)+1.25*np.sin(4*a),0,0))
    tools=deepcopy(it);mount(q,h,tools,c)
    for k,v in tools.items():
        if side(k)==1: continue
        blade=matrix(v[:,3:7])[:,:,1]
        rotate(q,37,N,aim(blade,unit(blade*[.26,1,1])))
    seed=q.copy()
    offset=np.zeros(65)
    for _ in range(10):
        q=seed.copy()
        for j,k,w in [(1,12,1),(12,30,.12),(30,35,1),(35,N,.12)]:
            rotate(q,j,k,spin(offset*w,0,0))
        tools=deepcopy(it);mount(q,h,tools,c)
        for k,v in tools.items():
            j=14 if side(k)==1 else 37
            blade=matrix(v[:,3:7])[:,:,1]
            speed=np.diff(np.degrees(np.unwrap(np.arctan2(blade[:,2],blade[:,1]))))
            reserve=np.logaddexp(0,(2.91-speed)*5)/5
            broad=np.maximum(0,speed-4)*np.sin(2*a[:-1]+np.pi/32)**2
            delta=gaussian_filter1d(reserve-reserve.sum()*broad/broad.sum(),.78,mode='wrap')
            rotate(q,j,j+16,spin(np.r_[0,np.cumsum(delta)],0,0))
        tools=deepcopy(it);mount(q,h,tools,c)
        I,L=sampled(fk(q,h),tools)
        drift=(np.sum(L/I)/np.sum(1/I)-L)/I/120
        offset+=1.22*np.degrees(np.r_[0,np.cumsum(drift)])
    return q@transpose(ref)

def wheel(slot,q,h,it,c):
    x=np.arange(len(q))
    before=mass_center(q,h,it,c)
    start=slot.endswith('start');finish=slot.endswith('finish')
    u=(x-132 if start else x)%64
    w=smoothstep((x-49)/19) if start else 1-smoothstep((x-9)/30) if finish else np.ones(len(x))
    ref=load_ad('dual','atk_flurry_loop')[2][u,4]
    align=q[:,4]@transpose(ref)
    correction=align[:,None]@shape()[u]@transpose(align)[:,None]
    q[:]=blend(q,correction@q,w)
    if start:
        # The trailing knee stays open through launch. Unwind a little
        # earlier to carry the counter-swing into the rising stroke.
        rotate(q,1,N,spin(1.65*peak(x,40,54,68),0,0))
    if finish:
        rotate(q,12,30,spin(-2.7*np.sin((x-29.5)*.32)*peak(x,19,29,40),0,0))
    h+=before-mass_center(q,h,it,c)

