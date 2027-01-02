"""Balance a one-revolution transverse roll in the translating COM frame."""
from action_ad import *
from inertia import sampled
from skating import curve
from scipy.ndimage import gaussian_filter1d

def center(q,h,it,c):
    tools=deepcopy(it)
    mount(q,h,tools,c)
    return barycenter(fk(q,h),tools)

def hinge(q,p,j,amount,share):
    # Positive amount opens the elbow or knee. Split it about the bend
    # plane so that the implement retains its attack direction.
    u=p[:,j+1]-p[:,j];v=p[:,j+2]-p[:,j+1]
    a=unit(np.cross(u,v))
    def about(x):
        return R.from_rotvec(a*np.deg2rad(x)[:,None]).as_matrix()
    q[:,j]=about(share*amount)@q[:,j]
    rotate(q,j+1,j+(18 if j in (12,35) else 4),about((share-1)*amount))

def orbit():
    # Low-frequency periodic perturbations provide a reproducible balance
    # variation at each quarter of the spin. No white noise on the joints.
    rng=np.random.default_rng(17039)
    u=np.arange(65)*np.pi/32
    def irregular():
        return sum(a*np.sin(f*u+rng.uniform(0,2*np.pi)) for f,a in [(1,1),(2,.37),(3,.14)])
    return spin(0,3.15*irregular(),3.55*irregular())

@lru_cache(None)
def correction():
    t,h,ac,it,c=load_ac('dual','atk_flurry_loop')
    q=ac.copy()
    p=fk(q,h)
    a=np.arange(65)*np.pi/32
    # The recovering side folds earlier than the driving side. As the
    # striking arm opens, retract the opposite leg and turn out the boot.
    for j,d in [(7,1),(30,-1)]:
        knee=19+19*d*np.sin(a-.78)+7*np.cos(2*a+.4*d)
        hinge(q,p,j,knee,.42)
        steer=spin(-5*d*np.sin(a),9*d*np.cos(a-.24),8*np.sin(a-.4*d))
        rotate(q,j,j+4,ac[:,1]@steer@transpose(ac[:,1]))
        rotate(q,j+2,j+4,q[:,j+2]@spin(10*np.sin(a-.56*d),4*d*np.cos(a),0)@transpose(q[:,j+2]))
    for j,d in [(12,1),(35,-1)]:
        ext=20+9*d*np.cos(a-.1)+3*np.cos(2*a-.6*d)
        hinge(q,p,j,ext,.68)
        sweep=spin(2.6*d*np.sin(a-.5),7*d*np.sin(a-.8),6*np.cos(a+.42*d))
        rotate(q,j,j+18,ac[:,4]@sweep@transpose(ac[:,4]))
        palm=spin(-5.75*np.sin(2*a)-.89*np.sin(4*a),0,0)
        rotate(q,j,j+18,palm)
        rotate(q,j+2,j+18,spin(7.0*np.sin(a)+7.4*np.sin(2*a)+2.0*np.sin(4*a),0,0))
    # The waist and shoulders anticipate the next reversal in radius.
    wind=4*np.sin(a-.44)-4*np.sin(2*a-.3)
    for j,k,w in [(1,2,1),(2,3,.7),(3,4,.3),(7,11,1),(30,34,1)]:
        rotate(q,j,k,spin(wind*w,0,0))
    rotate(q,5,7,ac[:,4]@spin(4*np.sin(2*a),-7*np.sin(a-.4),3*np.sin(a))@transpose(ac[:,4]))
    # Keep the moment of the whole rig about X, not the speed of the
    # rib cage alone. Distribute the residual away from the striking arm.
    base=q.copy();offset=np.zeros(65);tilt=orbit()
    for iteration in range(8):
        q=base.copy()
        for j,k,w in [(1,12,1),(12,30,.11),(30,35,1),(35,N,.11)]:
            rotate(q,j,k,tilt@spin(w*offset,0,0))
        tools=deepcopy(it);mount(q,h,tools,c)
        for k,v in tools.items():
            # Let the blade glide through the widest sector. Share a
            # small amount of angular travel with the adjacent fast sector
            # by rolling the palm around the moving hand, not the pelvis.
            j=14 if side(k)==1 else 37
            blade=matrix(v[:,3:7])[:,:,1]
            speed=np.diff(np.degrees(np.unwrap(np.arctan2(blade[:,2],blade[:,1]))))
            reserve=np.logaddexp(0,(2.69-speed)*5)/5
            broad=np.maximum(0,speed-4)*np.sin(2*a[:-1]+np.pi/32)**2
            change=reserve-reserve.sum()*broad/broad.sum()
            delta=gaussian_filter1d(change,.78,mode='wrap')
            rotate(q,j,j+16,spin(np.r_[0,np.cumsum(delta)],0,0))
        tools=deepcopy(it);mount(q,h,tools,c)
        I,L=sampled(fk(q,h),tools)
        error=(np.sum(L/I)/np.sum(1/I)-L)/I/120
        offset+=1.29*np.degrees(np.r_[0,np.cumsum(error)])
    return q@transpose(ac)

def tune_axis(q,x,slot):
    start=slot.endswith('start')
    finish=slot.endswith('finish')
    u=x-132 if start else x
    target=correction()[u%64]
    w=smoothstep((x-41)/27) if start else 1-smoothstep((x-12)/26) if finish else np.ones(len(x))
    # Transport the correction by the existing bank. Apply it in the
    # rotating body frame during the dive and the opening for landing.
    ref=load_ac('dual','atk_flurry_loop')[2][u%64,4]
    basis=q[:,4]@transpose(ref)
    target=basis[:,None]@target@transpose(basis)[:,None]
    for j,k in [(1,7),(7,11),(11,30),(30,34),(34,N)]:
        q[:,j:k]=blend(q[:,j:k],target[:,j:k]@q[:,j:k],w)

def wheel(slot,q,h,it,c):
    x=np.arange(len(h))
    before=center(q,h,it,c)
    start=slot.endswith('start');finish=slot.endswith('finish')
    tune_axis(q,x,slot)
    dest=before.copy()
    if start:
        # Continue upwards and forwards from the loaded leg. Remove the
        # backward COM excursion in the banking interval of the control.
        l=signfix(quat(unpack_q(q)))
        w=smoothstep((x-42)/10)*(1-smoothstep((x-61)/7))
        q[:]=world(matrix(mix(l,gaussian_filter1d(l,2.6,axis=0),w)))
        dest[:,0]=curve(x,[(40,before[40,0],.0005),(83,0,0),(132,0,0)])
        dest[:,1]=2.251-2.407*((132-x)/120)**2
        dest[:,2]=curve(x,[(40,before[40,2],.005),(76,.41,.0116),(132,1.18,.0140625)])
        lift=dest[:,1].copy()
        dest=mix(before,dest,smoothstep((x-37)/8))
        dest[:,1]=mix(before[:,1],lift,smoothstep((x-37)/3))
        for j in (0,2):
            arc=curve(x,[(38,before[38,j],(before[39,j]-before[37,j])/2),
                         (48,dest[48,j],(dest[49,j]-dest[47,j])/2)])
            dest[38:49,j]=arc[38:49]
    if finish:
        # Keep the terminal strike from the control. Smooth its descent
        # in the COM frame before weight transfers to the forward boot.
        for j in range(3):
            arc=curve(x,[(19,before[19,j],(before[20,j]-before[18,j])/2),
                         (47,before[47,j],(before[48,j]-before[46,j])/2)])
            dest[19:48,j]=arc[19:48]
    if start or finish:
        # Lead the turn from the shoulders. Extend on the way up and
        # fan out before the landing drive while continuing the roll.
        open_up=peak(x,28,44,65) if start else peak(x,14,29,44)
        for j,d in [(12,1),(35,-1)]:
            hinge(q,fk(q,h),j,12*open_up,.7)
            rotate(q,j,j+18,spin(0,d*9*open_up,0))
        if start:
            rotate(q,35,N,spin(-23*peak(x,36,54,68),0,0))
            launch_tangent(q)
            coil(x,q)
        else:
            rotate(q,35,N,spin(0,-12*peak(x,14,28,43),0))
    if start or finish:
        momentum(q,h,it,c,41 if start else 13,68 if start else 46)
    h+=dest-center(q,h,it,c)
    if start or finish:
        from stance import soften
        for j in (9,32):
            z=soften(q,h,j,1,49,1.55) if start else soften(q,h,j,35,150,2.9)
            q[:,j-2:j+2]=z[:,j-2:j+2]


def launch_tangent(q):
    # Fit the last banking arc to the actual first derivatives of the
    # turn. The end conditions preserve angular speed and acceleration.
    from scipy.interpolate import BPoly
    a,b=54,68
    l=unpack_q(q)
    ref=l[b]
    r=R.from_matrix((l[a-2:b+3]@transpose(ref)).reshape(-1,3,3)).as_rotvec().reshape(b-a+5,N,3)
    def d(i,sign):
        k=r[i+sign]-r[i]
        acc=r[i+2*sign]-2*r[i+sign]+r[i]
        return [r[i],sign*(k-.5*acc),acc]
    spline=BPoly.from_derivatives([a,b],[d(2,-1),d(-3,1)])
    out=spline(np.arange(a,b))
    l[a:b]=R.from_rotvec(out.reshape(-1,3)).as_matrix().reshape(-1,N,3,3)@ref
    q[a:b]=world(l[a:b])

def coil(x,q):
    # Let the pushing leg trail briefly after leaving the ground.
    pitch=curve(x,[(41,0,0),(51,17,1.6),(57,20,-.6),(68,0,0)])
    rotate(q,30,34,spin(pitch,0,0))
    # Raise the heel into the tuck and free the toe.
    rotate(q,31,34,q[:,31]@spin(11*peak(x,41,52,65),0,0)@transpose(q[:,31]))

def momentum(q,h,it,c,a,b):
    # Keep rotations entering and leaving the bank. Redistribute the
    # transient component about the eventual roll axis over the whole
    # opening instead of driving it in a single acceleration burst.
    tools=deepcopy(it);mount(q,h,tools,c)
    I,L=sampled(fk(q,h),tools)
    u=np.arange(len(L))+.5
    gate=smoothstep((u-a)/5)*smoothstep((b-u)/5)
    impulse=(gaussian_filter1d(L,3.45)-L)*gate/I
    impulse-=gate*impulse.sum()/gate.sum()
    angle=np.degrees(np.r_[0,np.cumsum(impulse)]/120)
    rotate(q,1,N,spin(angle,0,0))
