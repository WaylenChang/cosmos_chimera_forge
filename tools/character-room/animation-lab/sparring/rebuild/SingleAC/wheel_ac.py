"""A standing takeoff before the transverse wheel and a loaded single-knee finish."""
from action_ac import *
from skating import curve
from inertia import sampled
from scipy.ndimage import gaussian_filter1d

def ring(q,x,offset=0):
    # One complete turn in 64 ticks. Each pass rolls through the marker.
    # Keep a positive angular speed even at the widest extension.
    a=x*np.pi/32
    pulse=20*np.sin(2*a)+3.6*np.sin(4*a)
    waist=9*np.cos(2*a-.32)+5*np.sin(a)
    Rbody=spin(np.degrees(a)+offset,0,0)
    for lo,hi,f in ((1,2,1),(2,3,.62),(3,4,.35),(4,7,0),(7,11,1),(11,12,0),(30,34,1),(34,35,0)):
        rotate(q,lo,hi,spin(f*waist,0,0)@Rbody)
    for j,d in ((7,1),(30,-1)):
        rotate(q,j,j+4,q[:,j]@spin(-10*d*np.sin(a),7*d*np.sin(a),6*np.sin(2*a))@transpose(q[:,j]))
        rotate(q,j+1,j+4,q[:,j+1]@spin(19*d*np.sin(a)+7*np.cos(2*a),0,0)@transpose(q[:,j+1]))
    for j,d in ((12,1),(35,-1)):
        rotate(q,j,j+18,spin(np.degrees(a)+pulse,0,0))
        # The blades remain separated even when the free arm comes forward.
        rotate(q,j,j+18,spin(0,3*d*np.sin(a),3*np.sin(2*a)))
    return q
@lru_cache(None)
def circle():
    t,h,base,it,c=load_ab('dual','atk_flurry_loop')
    x=np.arange(65);offset=np.zeros(65)
    def pose():
        q=ring(np.tile(base[0:1],(65,1,1,1)),x,offset)
        temp=deepcopy(it);mount(q,h,temp,c)
        return q,temp
    for _ in range(6):
        q,temp=pose();I,L=sampled(fk(q,h),temp)
        # Most of the body carries the angular correction, the blades keep
        # their prescribed orbit. Iterate the residual on the other links.
        delta=np.r_[0,np.cumsum((np.sum(L/I)/np.sum(1/I)-L)/I/120)]
        offset+=np.degrees(delta)*1.36
    q,temp=pose()
    return q
def airpose(u):
    return circle()[np.mod(u.astype(int),64)].copy()
def localmix(a,b,w):
    # Preserve joint articulation while rotating the character as a whole.
    A=signfix(quat(unpack_q(a)));B=signfix(quat(unpack_q(b)))
    i=np.argmin(abs(w-.5))
    B*=np.where((A[i]*B[i]).sum(-1,keepdims=True)<0,-1,1)
    return world(matrix(mix(A,B,w)))
def center(q,h,it,c):
    clone=deepcopy(it);mount(q,h,clone,c)
    return barycenter(fk(q,h),clone)
def wheel(slot,q,h,it,c):
    x=np.arange(len(q))
    if slot.endswith('loop'):
        q[:]=circle()
        h+=np.c_[x*0,2.251-.024*(1-np.cos(x*np.pi/32)),.9*x/64]-center(q,h,it,c)
    elif slot.endswith('start'):launch(x,q,h,it,c)
    else:land(x,q,h,it,c)


def launch(x,q,h,it,c):
    # Push off two feet, then send the left knee up past the supporting leg.
    # Build the rotation during extension and clear both feet before banking.
    q[:]=q[0].copy()
    origin=fk(q,h[:1].repeat(len(x),0))[0]
    h[:]=h[0].copy()
    u=curve(x,[(0,0,0),(26,-.227,0),(42,.034,.037),(54,.46,.034),(70,.89,.018)])
    h[:,1]+=u
    load=peak(x,0,22,48)
    drive=peak(x,24,47,72)
    h[:,2]+=-.091*load+.052*drive
    h[:,0]-=.057*peak(x,22,40,62)
    for j,end,f in [(1,2,.3),(2,3,.55),(3,4,.82),(4,7,1),(11,30,1),(34,N,1)]:
        rotate(q,j,end,spin(25*f*load-7*drive,-14*load-23*f*drive,-10*drive))
    for j in (12,35):
        rotate(q,j,j+18,spin(86*load-55*drive,0,0))
    p=fk(q,h)
    # Lift the free knee while the supporting foot rolls off the toe.
    for j in (9,32):
        goal=np.tile(origin[j],(len(q),1))
        if j==9:
            goal+=smoothstep((x-29)/23)[:,None]*[.046,.54,.33]
        else:
            angle=peak(x,33,47,71)
            for k in (32,33):q[:,k]=spin(29*angle,0,0)@q[:,k]
            goal[:,2]+=.061*angle
        p=fk(q,h)
        goal[:,1]=np.maximum(goal[:,1],p[:,j,1]-shoes(p,q,j)[0]+.002)
        if j==32:goal[:,1]+=np.maximum(0,h[:,1]-.842)
        swivel(q,p,j-2,goal)
    # Unroll the wheel into the rising posture. Blend in joint space only
    # over the portion where the spin is winding on, never over a revolution.
    u=curve(x,[(34,-78,0),(68,-64,1),(132,0,1)])
    b=airpose(np.floor(u))
    b=blend(b,airpose(np.ceil(u)),u-np.floor(u))
    tilt=curve(x,[(33,0,0),(43,12,2.35),(58,70,3.45),(68,90,0)])
    rotate(b,1,N,spin(0,0,90-tilt))
    new=localmix(q,b,smoothstep((x-35)/33))
    new[:,7:11]=localmix(q,b,smoothstep((x-38)/30))[:,7:11]
    new[:,30:34]=localmix(q,b,smoothstep((x-42)/26))[:,30:34]
    q[:]=soft(new,x,26,68,4.8)
    p=fk(q,h)
    for j in (9,32):
        goal=p[:,j]+slip_correct(p,q,j)
        lift=shoes(p,q,j)[0]
        goal[:,1]+=np.maximum(0,.002-lift)
        swivel(q,p,j-2,goal)
    path=np.c_[x*0,2.251-2.48*((x-132)/120)**2,.9+(x-132)*.9/64]
    h+=smoothstep((x-43)/22)[:,None]*(path-center(q,h,it,c))

def land(x,q,h,it,c):
    # Continue the actual wheel through the release before unbanking.
    u=curve(x,[(0,0,1),(17,17,1),(40,32,0)])
    b=blend(airpose(np.floor(u)),airpose(np.ceil(u)),u-np.floor(u))
    rotate(b,1,N,spin(0,0,90*smoothstep((x-15)/30)))
    q[:]=soft(localmix(b,q,smoothstep((x-12)/31)),x,13,44,3.1)
    path=np.c_[x*0,curve(x,[(0,2.251,0),(21,1.94,-.033),(40,1.19,-.043),(49,.8,-.032)]),1.6875*x/120]
    h+=(1-smoothstep((x-25)/23))[:,None]*(path-center(q,h,it,c))
    settle=smoothstep((x-42)/19)*(1-smoothstep((x-80)/51))
    h+=settle[:,None]*(np.array([.018,.423,.813])-h)
    for j,end,f in [(2,3,.35),(3,4,.68),(4,7,1),(11,30,1),(34,N,1)]:
        rotate(q,j,end,spin(f*18*settle,0,0))
    rotate(q,5,7,spin(-21*peak(x,63,84,128),0,0))
    rotate(q,35,N,spin(22*settle,0,0))
    # Share pronation with the radius on the way back to the guard.
    # Local X is the forearm axis. The blade and palm stay on their paths.
    q[:,36]=q[:,36]@spin(-18*smoothstep((x-30)/70),0,0)
    for j,d in ((9,1),(32,-1)):
        t0=36 if d==1 else 34
        a=48 if d==1 else 47
        lo,hi=(83,109) if j==9 else (106,132)
        w=smoothstep((x-t0+9)/(a-t0+9))*(1-smoothstep((x-lo)/(hi-lo)))
        for k in (j,j+1):q[:,k]=blend(q[:,k],spin(63 if d==1 else 0,8*d,0),w)
        p=fk(q,h);goal=p[:,j].copy()
        y=shoes(p,q,j)[0]
        aimpt=[.169,0,.456] if d==1 else [-.156,0,1.027]
        goal=mix(goal,aimpt,w)
        goal[:,1]=p[:,j,1]-y+.002+np.maximum(0,y-.002)*(1-w)+.094*peak(x,lo-1,(lo+hi)/2,hi+1)
        goal[:,1]+=np.maximum(0,h[:,1]-.682)*smoothstep((x-31)/10)*(1-smoothstep((x-48)/6))
        if j==9:goal[:,1]+=.051*peak(x,42,47,52)
        else:goal[:,1]+=.023*peak(x,45,48,51)
        goal=mix(p[:,j],goal,smoothstep((x-31)/12)*(1-smoothstep((x-130)/14)))
        v=goal-p[:,j-2];r=norm(v)
        w0=smoothstep((x-26)/10)*(1-smoothstep((x-48)/13))
        goal-=unit(v)*((r-.672+np.sqrt((r-.672)**2+.00055))*.5*w0)[:,None]
        swivel(q,p,j-2,goal)

    p=fk(q,h)
    for j in (9,32):swivel(q,p,j-2,p[:,j]+slip_correct(p,q,j))

def soft(q,x,a,b,r):
    local=signfix(quat(unpack_q(q)))
    keep=smoothstep((x-a)/10)*(1-smoothstep((x-b+9)/9))
    return world(matrix(mix(local,gaussian_filter1d(local,r,axis=0),keep)))
