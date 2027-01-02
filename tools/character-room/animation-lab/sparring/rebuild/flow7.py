"""R7: speed-limited recoveries and state-matched transitions for the 828C greatsword."""
from armed6 import *
import math
from scipy.interpolate import PchipInterpolator
HZ=120
SLOT7='sword_2h_r7'
DEST7=OUT/'B'/(SLOT7+'.glb')
PARENT='2adab21a994c304f4af13e33254c94218134711fc82d6306f35128f792ab284c'
assert sha(OUT/'B'/(SLOT6+'.glb'))==PARENT
# Estimated component mass fractions, axial position and length (m) about the shared hold.
# Blade, guard, grip and pommel. Tune for the actual prop when its mass is specified.
mass=4.2
parts=np.array([[.69,.744,1.275],[.14,.152,.065],[.085,-.003,.222],[.085,-.133,.04]])
com=float(parts[:,0]@parts[:,1])
inertia=float(mass*parts[:,0]@(parts[:,1]**2+parts[:,2]**2/12))
gravity=9.81
brake=54.
gravityMoment=mass*gravity*com
model=dict(massKg=mass,centreM=com,inertiaKgM2=inertia,gravity=gravity,brakeNm=brake,assumed=True)
Z=np.array([1.,0.,1.])
def role(n):return slots.get(codes.get(n),codes.get(n,n))
def part(x,i):return tuple(a[i] for a in x)
def size(x):return len(x[0])
def copy7(x):return tuple(a.copy() for a in x)
def same(x,n):return tuple(broadcast(a,n) for a in x)
def move(x,v):
    h,q,o,m=x
    return h+v,q,o+v,m
def cat(*xs):return tuple(np.concatenate(a) for a in zip(*xs))
def tip(x):return x[2]+L*x[3][:,:,1]
def omega(m):return R.from_matrix(m[1:]@transpose(m[:-1])).as_rotvec()*HZ
def phase(n):return np.linspace(0,1,n)
def points(x):return fk(x[1],x[0])
@lru_cache(None)
def source(n):
    t,p,q,i,e=get('B',SLOT6,role(n))
    assert e['id']==codes[n]
    return move((p[:,1],q,i[key][:,:3],matrix(i[key][:,3:7])),-p[0,1]*Z)
def endpoint(n,k=0):
    x=source(n)
    return move(part(x,k),-x[0][k]*Z)
def sample7(x,u):
    h,q,o,m=x
    i=np.minimum(np.floor(u).astype(int),len(h)-2)
    a=u-i
    return mix(h[i],h[i+1],a),blend(q[i],q[i+1],a),mix(o[i],o[i+1],a),blend(m[i],m[i+1],a)
def adjust_floor(x):
    h,q,o,m=x
    y=skin_floor(q,fk(q,h))
    rise=np.maximum(.00095-y,0)
    return move(x,col(0,rise,0))

def arms(x,elbow):
    h,q,o,m=x;p=fk(q,h)
    for j,s in [(14,1),(37,-1)]:
        a=p[:,j-2];b=elbow[j];goal=elbow[j+1]
        d=unit(goal-a);l=norm(goal-a)
        along=(.24**2-.223**2+l*l)/(2*l)
        mid=a+along[:,None]*d
        pole=unit(b-a-d*dot(b-a,d)[:,None])
        b=mid+pole*np.sqrt(np.maximum(0,.24**2-along**2))[:,None]
        # Preserve the transported forearm pronation across the easing window.
        for k,v in [(j-2,b-a),(j-1,goal-b)]:
            q[:,k]=aim(q[:,k,:,0]*s,unit(v))@q[:,k]
    return x

def combine(a,b,w,weapon=None,settle=0.,path='',free=0):
    # Both targets are in one travelling actor frame. Keep palms in sword space.
    ha,qa,oa,ma=a;hb,qb,ob,mb=b
    if weapon is None:weapon=w
    h=mix(ha,hb,w);q=blend(qa,qb,w);m=blend(ma,mb,weapon)
    o=h+mix(oa-ha,ob-hb,w)
    if np.ndim(settle):
        h[:,1]-=settle
        o+=col(0,-.66*settle,.56*settle)
        q[:,2:5]=q[:,2:5]@spin(settle*115,0,0)[:,None]
    p=fk(q,h);p1=fk(qa,ha);p2=fk(qb,hb)
    n=len(h);data={};elbow={}
    for j,s,station in [(14,1,STATIONS[0]),(37,-1,STATIONS[1])]:
        u=transpose(ma)@qa[:,j];v=transpose(mb)@qb[:,j]
        hold=blend(u,v,weapon)
        q[:,j]=m@hold
        for k in range(j+1,j+16):
            q[:,k]=m@blend(transpose(ma)@qa[:,k],transpose(mb)@qb[:,k],weapon)
        if j==14 and path=='carry':
            q[:,j:j+16]=axisroll(m,-2*np.pi*weapon)[:,None]@transpose(m)[:,None]@q[:,j:j+16]
        delta=station*m[:,:,1]-grip_offset(q[:,j],s)
        hint=h+mix(p1[:,j-1]-ha,p2[:,j-1]-hb,w)
        if path=='guard' and j==14:
            # Release on the rear side, walk around the quillon, then seat the open palm.
            z=free
            v1=mul(transpose(ma),p1[:,j]-oa);v2=mul(transpose(mb),p2[:,j]-ob)
            openw=quint((z-.12)/.64)
            wrist=blend(u,v,openw)
            q[:,j]=m@wrist
            for k in range(j+1,j+16):
                q[:,k]=m@blend(transpose(ma)@qa[:,k],transpose(mb)@qb[:,k],quint((z-.04)/.5))
            rel=mix(v1,v2,quint((z-.26)/.57))
            rel[:,0]-=.148*window(z,.06,.32,.8,.99)
            rel[:,2]-=.083*window(z,.04,.24,.64,.96)
            delta=mul(m,rel)
            hint+=col(.146,-.018,.04)*window(z,.03,.28,.74,.96)[:,None]
        data[j]=delta
        elbow[j]=hint
    for _ in range(7):
        for j,delta in data.items():
            d=o+delta-p[:,j-2]
            o-=unit(d)*np.maximum(0,norm(d)-.458)[:,None]
    for j in data:elbow[j+1]=o+data[j]
    x=arms((h,q,o,m),elbow)
    return x

ports={'low':endpoint('adv_idle'),'high':endpoint('adv_roll'),'rear':endpoint('adv_roll_backward'),
       'guard':endpoint('def_guard'),'crouch':endpoint('atk_rise'),'spin':endpoint('atk_whirlwind_loop')}
for n in gaits:ports[n[4:]]=endpoint(n)

def route(n):
    if n in defence:return 'guard','guard'
    if n in gaits:return n[4:],n[4:]
    if n=='atk_whirlwind_start':return 'low','spin'
    if n=='atk_whirlwind_loop':return 'spin','spin'
    if n=='atk_whirlwind_finish':return 'spin','high'
    if n in ('atk_roll_backward','adv_roll_backward'):return 'rear','rear'
    if 'roll' in n or n.startswith('hit_') or n=='wpn_idle':return 'high','high'
    if n=='atk_dash':return 'run','high'
    if n=='atk_rise':return 'crouch','rear'
    if n=='atk_sneak_rise':return 'sneak','rear'
    if n in ('atk_sweep','atk_front','atk_jump','atk_whirlwind'):return 'low','high'
    if n=='atk_sweep_l':return 'low','rear'
    return 'low','low'

def physical_clock(a,b,minimum=.38):
    # Integrate a bounded two-handed drive along a rotation. Work against gravity on the lift.
    ang=R.from_matrix(b[3]@a[3].T).as_rotvec()
    rad=norm(ang)
    dist=norm((a[2]-a[0])-(b[2]-b[0]))
    if rad<.001:return max(minimum,1.6*dist)
    axis=ang/rad
    moment=dot(axis,np.cross(a[3][:,1],[0,-gravityMoment,0]))
    acc=(brake+moment)/inertia
    dec=(brake-moment)/inertia
    # A minimum-jerk drive peaks near 5.77 radians per normalized second squared.
    return max(minimum,math.sqrt(5.78*rad/min(acc,dec)),1.8*dist)

def shift_feet(x,a,b,t):
    # Stagger stance changes so that the loaded foot stays behind until the other lands.
    h,q,o,m=x;p=fk(q,h);pa=fk(a[1],a[0]);pb=fk(b[1],b[0])
    right_first=pa[0,32,1]+pb[-1,9,1]>pa[0,9,1]+pb[-1,32,1]
    for j in [7,30]:
        i=j+2
        d=norm(pb[-1,i]-pa[0,i])
        if d<.025:continue
        early=(j==30)==right_first
        u=quint((t-(.0 if early else .4))/.60)
        lift=4*u*(1-u)*min(.059,d*.29)
        target=mix(pa[:,i],pb[:,i],u)+col(0,lift,0)
        solve(q,j,p[:,j],target,p[:,j+1])
        for toe in [i,i+1]:q[:,toe]=blend(a[1][:,toe],b[1][:,toe],u)
    return x

def bridge(start,end):
    x,y=ports[start],ports[end]
    path='guard' if 'guard' in (start,end) else ('carry' if any(j in (start,end) for j in ('walk','run')) else '')
    reverse=start in ('walk','run','guard','sneak') and end in ('low','high')
    if reverse:x,y=y,x
    duration=physical_clock(x,y,.52 if not path else (.90 if path=='carry' else 1.26))
    n=1+round(HZ*duration);a=same(x,n);b=same(y,n);t=phase(n)
    # Torso begins to gravityMoment, the blade lags and then settles with the weight.
    w=quint(np.clip(t/.94,0,1))
    sag=np.clip((x[3][1,1]-y[3][1,1])*gravityMoment/brake,-.4,.4)
    drive=quint(np.clip((t-.041)/.959,0,1))
    drive+=sag*drive*(1-drive)
    take=combine(a,b,w,drive,.021*np.sin(t*np.pi)**2,path,t)
    take=adjust_floor(shift_feet(take,a,b,t))
    for j in range(4):take[j][0]=x[j];take[j][-1]=y[j]
    return part(take,slice(None,None,-1)) if reverse else take

def spin7(x,port,delta):
    h,q,o,m=x
    # Signed phase continues across the cut. A fixed yaw rate over the common contact key
    # replaces the stop at the end of R6's turn.
    r=spin(0,delta*400/HZ,0)
    return h,r[:,None]@q,h+mul(r,o-h),r@m

def boundary(port,t):
    x=same(ports[port],len(t))
    if port=='spin':return spin7(x,port,t)
    if 'adv_'+port in gaits:
        g=source('adv_'+port)
        a=same(part(g,-6),len(t))
        b=same(part(g,5),len(t))
        # Transport the stride's mean local velocity across its seam.
        z=np.clip(t,-4,4)/10.
        h=x[0]+(b[0]-a[0])*z[:,None]
        o=x[2]+(b[2]-a[2])*z[:,None]
        def swing7(v,w,r):
            v=R.from_matrix((w@transpose(v)).reshape(-1,3,3)).as_rotvec().reshape(r.shape[:-1])
            return R.from_rotvec(mix(np.zeros_like(v),v,z).reshape(-1,3)).as_matrix().reshape(r.shape)@r
        return h,swing7(a[1],b[1],x[1]),o,swing7(a[3],b[3],x[3])
    return x

def seal(x,port,start,count):
    if port=='guard':
        # Guard is already an open-palm pose on both sides.
        count=10
    ix=slice(0,count) if start else slice(-count,None)
    c=part(x,ix);delta=(c[0][0 if start else -1]-ports[port][0])*Z
    k=np.arange(count) if start else np.arange(1-count,1)
    other=move(boundary(port,k),delta)
    gain=quint((abs(k)-1)/(count-2))
    if port=='guard':
        section=tuple((mix if j in (0,2) else blend)(a,b,gain) for j,(a,b) in enumerate(zip(other,c)))
    else:section=combine(other,c,gain)
    for i,v in enumerate(adjust_floor(section)):
        x[i][ix]=v
        for k0 in (0,1) if start else (-1,-2):x[i][k0]=other[i][k0]

def brake_tail(x,n):
    # Back-propagate the available stopping energy from the end of the authored lift.
    # Time scaling changes no contact key and leaves the original path intact.
    h,q,o,m=x
    w=omega(m);speed=norm(w)
    tangent=unit(w)
    torque=dot(tangent,np.cross(m[:-1,:,1],[0,-gravityMoment,0]))
    dec=np.maximum(1,(brake-torque)/inertia)
    start=len(m)-1-n
    speed=speed[start:];dec=dec[start:]
    ds=speed/HZ
    room=np.cumsum((dec*ds)[::-1])[::-1]-.5*ds*dec
    budget=np.sqrt(2*room)
    # Include COM translation, even on a mostly sliding entry.
    v=norm(np.diff((o+com*m[:,:,1])[start:],axis=0))*HZ
    limit=np.minimum(5.55,budget)
    stretch=np.maximum.reduce([np.ones(n),speed/np.maximum(.26,limit),v/3.45])
    ease=quint(phase(n)*3.)
    stretch=1+ease*(np.minimum(6.5,lowpass(stretch,3.5))-1)
    clock=np.r_[0,np.cumsum(stretch)]
    z=np.linspace(0,clock[-1],int(round(clock[-1]))+1)
    return cat(part(x,slice(None,start)),sample7(part(x,slice(start,None)),np.interp(z,clock,np.arange(n+1))))

def coast(x,start):
    # Use distance along the existing point arc as the phase of the continuing turn.
    # A monotone clock retains each pose in order and the common boundary velocity.
    n=45
    ix=np.arange(n) if start else -1-np.arange(n)
    seg=part(x,ix)
    dist=norm(np.diff(tip(seg),axis=0))
    arc=np.r_[0,np.cumsum(dist)]
    rate=lowpass(dist,5)
    t=phase(n-1)
    w=quint((t-.02)/.82)
    rate=dist[0]*(1-w)+rate*w
    rate+=(arc[-1]-sum(rate))*np.sin(np.pi*t)**2/np.sum(np.sin(np.pi*t)**2)
    assert min(rate)>0
    u=np.interp(np.r_[0,np.cumsum(rate)],arc,np.arange(n))
    u[0],u[1],u[-1]=0,1,n-1
    for a,b in zip(x,sample7(seg,u)):a[ix]=b

def ease7(x,k):
    # Last part of the arc dissipates into the release. Discard no movement frames.
    a,b=route(k)
    hot={'atk_dash':69,'atk_sweep':66,'atk_front':74,'atk_jump':67,'atk_whirlwind':50,'atk_whirlwind_finish':50,'atk_roll':73,'atk_rise':61,'atk_sneak_rise':61,'atk_roll_backward':62}
    if k in hot:x=brake_tail(x,hot[k])
    if k=='atk_sweep_r' or k=='adv_idle':return x
    start=17 if a=='spin' else 11 if 'adv_'+a in gaits else 27
    end=23 if b=='spin' else 14 if 'adv_'+b in gaits else 29
    seal(x,a,True,start)
    if k in ('atk_jump_left','atk_jump_right','atk_jump_backward'):
        # The descending side cuts finish behind the flank. Turn the weight forward
        # with the trunk and settle the point before returning to low guard.
        start_pose=part(x,-1)
        target=move(ports[b],start_pose[0]*Z)
        count=1+round(physical_clock(start_pose,target,.45)*HZ)
        u=phase(count)
        take=combine(same(start_pose,count),same(target,count),quint(u),quint(u**1.12),.024*np.sin(np.pi*u)**2)
        x=cat(x,part(adjust_floor(take),slice(1,None)))
    seal(x,b,False,end)
    if a=="spin":coast(x,True)
    if b=="spin":coast(x,False)
    return x

@lru_cache(None)
def core(k):
    x=ease7(copy7(source(k)),k)
    if k in prefix:
        prev,ofs,length=prefix[k]
        y=core(prev)
        if k!='atk_rise':
            for v,w in zip(x,y):v[:length*4+1]=w[:length*4+1]
        else:
            # Crouch uses the held low part, with the root delta owned by the state transition.
            delta=x[0][0]-y[0][ofs*4]
            for v,w in zip(x,move(y,delta)):v[:length*4+1]=w[ofs*4:(ofs+length)*4+1]
            seal(x,"crouch",True,9)
    return x

from scipy.ndimage import maximum_filter1d
def effort(x):
    # Inverse dynamics about the accelerating grip. Axial inertia is much lower than swing inertia.
    h,q,o,m=x
    w=omega(m)
    axis=unit(m[1:,:,1]+m[:-1,:,1])
    axial=mass*.035**2
    momentum=inertia*w+(axial-inertia)*axis*dot(axis,w)[:,None]
    tau=np.gradient(momentum,axis=0)*HZ
    acceleration=np.gradient(np.diff(o,axis=0)*HZ,axis=0)*HZ
    support=np.cross(axis,mass*com*acceleration)
    grav=np.cross(axis,col(0,-gravityMoment,0))
    return tau+support,grav

def settle_clock(x,n,leave=0):
    # Determine local time cost from the torque budget in the direction of braking.
    # Preserve the strike and first recovery interval, and both moving gait endpoints.
    off=size(x)-n
    segment=part(x,slice(off,None))
    drive,g=effort(segment)
    demand=norm(drive)
    parallel=dot(unit(drive),g)
    capacity=np.sqrt(np.maximum(1,brake**2-dot(g,g)+parallel**2))+parallel
    rate=np.sqrt(demand/np.maximum(1,capacity))
    speed=norm(np.diff(tip(segment),axis=0))*HZ
    rate=np.maximum.reduce([np.ones(len(rate)),rate,speed/6.6])
    ease=quint(np.arange(len(rate))/min(18,.22*n))
    if leave:ease*=quint((np.arange(len(rate))[::-1]-leave)/9)
    weight=1+ease*(lowpass(maximum_filter1d(np.minimum(rate,3.6),6),4)-1)
    total=np.r_[0,np.cumsum(weight)]
    frames=round(total[-1])
    u=PchipInterpolator(total,np.arange(n))(np.linspace(0,total[-1],frames+1))
    return cat(part(x,slice(None,off)),sample7(segment,u))

links={}
for a,b in [('low','high'),('low','rear'),('low','crouch'),('high','guard'),('low','walk'),('low','sneak'),('low','run')]:
    for l,r in [(a,b),(b,a)]:links['via_'+l+'_'+r]=(l,r)
public=list(codes)
def states(name):return links[name] if name in links else route(name)
def chain(start,end):
    if start==end:return []
    todo=[(start,[])]
    seen={start}
    for port,path in todo:
        for k in [*links,'atk_whirlwind_start','atk_whirlwind_finish']:
            l,r=states(k)
            if l!=port or r in seen:continue
            if r==end:return path+[k]
            todo.append((r,path+[k]));seen.add(r)
    raise KeyError((start,end))

@lru_cache(None)
def final7(name):
    if name in links:
        a,b=links[name]
        x=copy7(bridge(a,b))
        if 'adv_'+a in gaits:seal(x,a,True,10)
        if 'adv_'+b in gaits:seal(x,b,False,10)
        return x
    x=core(name)
    if name.startswith('atk_') and not name.endswith(('wind_start','wind_loop')):
        marker=get('B',SLOT6,role(name))[4]['event']['tick']
        count=min(size(x)-marker-16,max(80,size(x)-size(source(name))+95))
        if count>24:x=settle_clock(x,count)
    return x

def string7(seq):
    result=final7(seq[0])
    for k in seq[1:]:
        x=final7(k)
        delta=(result[0][-1]-x[0][0])*Z
        result=cat(result,part(move(x,delta),slice(1,None)))
    return result

states7={k:dict(start=states(k)[0],end=states(k)[1]) for k in [*public,*links]}
plans={s:{t:[role(k) for k in chain(s,t)] for t in ports} for s in ports}
labels7=dict(low='低位',high='高位',rear='側持',crouch='蹲姿',guard='托劍',walk='步行',sneak='潛行',run='跑步',spin='旋轉')
def write7(doc,k,loop=False):
    start,end=states(k)
    seq=[k]+(chain(end,start) if loop else [])
    h,q,o,m=string7(seq)
    t=np.arange(len(h))/HZ
    items={};emit(items,key,o,m)
    if k in codes:
        old=get('B',SLOT6,role(k))[4]
        info=copy.deepcopy(old)
        event=info['event']
        if event:
            j=event['tick']
            track=o+L*m[:,:,1]
            event.update(trajectory=track.tolist(),base=(o+.225*m[:,:,1]).tolist(),reach=float(track[j,2]),times=t.tolist(),at=float(t[j]))
    else:
        info=dict(event={},route=k,id=k,support='transfer' if 'guard' in (start,end) else 'handle',
                  label=labels7[start]+' → '+labels7[end],source='828C',donors=[],transition=True)
    info.update(revision=7,start=start,end=start if loop else end,frames=len(t),duration=float(t[-1]),hips=h.tolist(),
                travel=float(h[-1,2]-h[0,2]),delta=((h[-1]-h[0])*Z).tolist(),segments=seq,
                coreFrames=size(final7(k)),floorMin=float(floor(q,fk(q,h)).min()))
    doc.take(codes[k] if loop else role(k),t,(fk(q,h),q),items,info)
def bake7(loop=False):
    doc=Asset();doc.add_prop(dict(key=key,name='Kit499sword'))
    doc.doc['asset']['extras']=dict(stem=STEM,bank='B',props=[key],control=sha(OUT/'B'/'sword_2h.glb'),
        revision=7,basis='m +Y up +Z facing',motionParent=PARENT,model=model,transitions={} if loop else plans,gripDepth=DEPTH)
    for k in public+([] if loop else list(links)):
        write7(doc,k,loop)
    dst=WORK/'greatsword-R7-loops.glb' if loop else DEST7
    tmp=dst.with_suffix('.partial');doc.save(tmp);tmp.replace(dst)
    print('Export',dst.name,sha(dst),len(doc.doc['animations']),flush=True)
if __name__=='__main__':bake7();bake7(True)
