"""Carry the weapon at the shield rim and drive a braced shoulder through impact."""
from revision import *
from force import support_shift
def arm(q,p,j,goal,pole,weight):
    # Preserve the donor's axial winding when changing the elbow plane.
    a,b,c=(p[:,i] for i in (j,j+1,j+2))
    d=unit(goal-a)
    r=norm(goal-a).clip(.08,.458)
    x=(.24**2-.223**2+r*r)/(2*r)
    v=pole-a
    mid=d*x[:,None]+unit(v-dot(v,d)[:,None]*d)*np.sqrt(.24**2-x*x)[:,None]
    for i,old,new in [(j,b-a,mid),(j+1,c-b,d*r[:,None]-mid)]:
        q[:,i]=blend(q[:,i],aim(old,new)@q[:,i],weight)
@lru_cache(None)
def drive(s):
    takes=[load_z(s,id) for id in PHASES]
    def join(data):return np.concatenate([data[0][:-1],data[1][:-1],data[2]])
    a,b,d=[r[1] for r in takes]
    h=join([a,b+a[-1]-b[0],d+a[-1]-b[0]+b[-1]-d[0]])
    q=join([r[2] for r in takes])
    it={k:join([r[3][k] for r in takes]) for k in takes[0][3]}
    x=np.arange(len(h))-72
    r=x-60
    w=smoothstep((x+66)/37)*(1-smoothstep((r-43)/57))
    wind=peak(x,-69,-42,-10)
    step=-np.cos(x*np.pi/15)*w
    push=peak(r,9,23,37)
    hit=peak(r,21,33,60)
    # The back foot drives through the face contact. The torso runs on
    # after arrest of the shield. Absorb into the lead knee before rising.
    shift=np.c_[-.028*wind+.025*push,.012*step-.056*wind-.032*hit-.019*w,
        -.069*wind+.047*w-.126*peak(r,0,15,25)+.052*peak(r,15,27,40)-.028*hit]
    # Preserve horizontal momentum by bending into the available leg
    # length rather than zeroing the drive near a straight stance leg.
    old=fk(q,h)
    h+=shift
    p=fk(q,h)
    extra=np.zeros(len(q))
    for j in (7,30):
        rfoot=p[:,j]-old[:,j+2]
        extra=np.maximum(extra,rfoot[:,1]-np.sqrt(np.maximum(.005,.709**2-rfoot[:,0]**2-rfoot[:,2]**2)))
    from scipy.ndimage import maximum_filter1d
    h[:,1]-=gauss(maximum_filter1d(extra,7),1.5)
    p=fk(q,h)
    for j in (7,30):swivel(q,p,j,old[:,j+2])

    lean=spin(6*w+4*wind+5*hit-4*push,-6*w-7*push,3*hit)
    for i,j in [(2,5),(11,14),(34,37)]:rotate(q,i,j,lean)
    p=fk(q,h)
    # Shorten the shield arm during the run. The face moves with the
    # planted chain instead of a free arm punch and checks on contact.
    burst=smoothstep((r-15)/10)-smoothstep((r-22)/14)
    z=.506-.006*wind+.083*burst-.046*hit+.005*step
    shield=h+np.c_[.067-.023*push+.008*np.sin(x*np.pi/30),.401+.02*push-.035*hit+.008*step,z]
    arm(q,p,12,shield,h+[.19,.04,.10],w)
    k=next(k for k in it if 'shield' in k)
    face=spin(-4*w+6*hit-2*burst,2*w-3*push,3*w)
    old=q[:,14].copy()
    mat=face@transpose(matrix(it[k][:,3:7]))
    rotate(q,14,30,blend(old,mat,w)@transpose(old))
    # Keep the inside edge of the grip on the weapon side of the rim.
    # A sword presents +Y, the cutting face of Kit542 presents +Z.
    p=fk(q,h)
    k=next(k for k in it if 'shield' not in k)
    axe=s=='axe_1h'
    target=h+np.c_[-.284-.015*push+.006*np.sin(x*np.pi/30),(.363 if axe else .433)+.012*step+.02*push,
                     (.415 if axe else .306)+.052*burst-.025*hit+.006*step]
    arm(q,p,35,target,h+[-.45,.15,.22],w)
    old=q[:,37].copy()
    if axe:
        working=spin(-7+step,-4+1.5*step,-7+3*push)
    else:
        axis=unit(np.c_[-.054+.018*step,.085+.018*step-.045*push,w*0+1])
        forearm=q[:,36,:,0]
        across=unit(forearm-dot(forearm,axis)[:,None]*axis)
        palm=np.stack([across,np.cross(axis,across),axis],-1)
        working=palm@matrix(it[k][:,3:7])
    desired=working@transpose(matrix(it[k][:,3:7]))
    offset=quat(desired@transpose(old))
    offset=signfix(offset)
    offset*=np.sign(offset[72,3])
    turn=matrix(mix(np.tile([0.,0.,0.,1.],(len(h),1)),offset,w))
    rotate(q,37,N,turn)
    if not axe:
        sweep=peak(x,-68,-45,-21)+peak(r,39,69,103)
        rotate(q,35,N,spin(-4*sweep,-26*sweep,0))
    return h,q,it,takes
def rush(s,slot):
    h,q,it,takes=drive(s)
    i=PHASES.index(slot);begin=[0,72,132][i]
    t,_,_,_,c=takes[i]
    window=slice(begin,begin+len(t))
    h=h[window].copy();h-=h[0]*[1,0,1]
    q=q[window].copy();it={k:v[window].copy() for k,v in it.items()}
    mount(q,h,it,c)
    return t,h,q,it,deepcopy(c)

