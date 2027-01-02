"""Grip memory, banked air wheel, planted cuts and shield rush for Z."""
from base_z import *
from copy import deepcopy
from stroke import pivot
from motion import peak
from scipy.ndimage import gaussian_filter1d
BLADES=STEMS[:2]
SHIELDS=STEMS[3:]
RUSH='atk_shield_charge_'
PHASES=[RUSH+x for x in ('start','loop','finish')]
STANCES={'idle_forward':'idle','adv_watch_forward':'adv_watch'}
def rotate(q,begin,end,turn):
    q[:,begin:end]=turn[:,None]@q[:,begin:end]
def limb(q,j,pitch,yaw,roll):
    frame=q[:,4]
    rotate(q,j-2,j+16,frame@spin(pitch,yaw,roll)@transpose(frame))
def angles(q):
    return np.degrees(np.unwrap(np.arctan2(q[:,4,0,2],q[:,4,2,2])))
def mount(q,h,it,c):
    p=fk(q,h)
    for k,v in it.items():
        d=side(k);j=14 if d==1 else 37
        f=np.asarray(c['turns'][k])
        if dagger(k):
            digits_w(q,j,d,f)
            rel=pivot(d,f)
        else:rel=matrix(v[:,3:7])
        v[:,:3]=p[:,j]+mul(q[:,j],seat(d,k))
        v[:,3:7]=quat(q[:,j]@rel)
def finish(t,q,h,it,c,slot):
    e=c['event']
    if e:
        k=e['key'];v=it[k];m=matrix(v[:,3:7])
        tip=v[:,:3]+(.18*m[:,:,2] if 'shield' in k else length(k)*m[:,:,1])
        ix=e['tick']
        e.update(base=v[:,:3].tolist(),trajectory=tip.tolist(),times=t.tolist(),at=float(t[ix]),reach=float(tip[ix,2]))
    delta=(h[-1]-h[0])*[1,0,1]
    c.update(note=c['id']+' · Y → Z',hips=h.tolist(),delta=delta.tolist(),travel=float(delta[2]),start=slot,end=slot,route=slot,frames=len(t),duration=float(t[-1]))
    return t,h,q,it,c
def turn_cut(s,q,h,c):
    # Store torque in the rib cage before the pivot. Transfer onto the
    # lead foot while opening the outside arm, then brake with the other.
    n=len(h);x=np.arange(n);a=c['event']['tick']
    heavy={'dual':0,'dagger_wand_1h':.08,'sword_1h':.45,'sword_shield_guard':.64,'axe_1h':1.}[s]
    u=x-a
    coil=peak(u,-108,-50,-9)
    drive=peak(u,-47,4,44)
    follow=peak(u,0,46+heavy*8,100)
    stop=peak(u,49,84,130)
    gate=smoothstep(np.minimum(x,n-1-x)/25)
    yaw=(-19*coil+22*drive-13*follow+9*stop)*gate
    bank=(-10*coil+14*drive-12*follow+4*stop)*gate
    pitch=(10*coil-7*drive+12*follow)*gate
    # Preserve the planted leg chains. The chest leans into the moving radius.
    chest=q[:,4].copy()
    for j,stopj,amount in [(2,3,.38),(3,4,.74),(4,7,1),(11,30,1),(34,N,1)]:
        frame=q[:,j if j<4 else 4] if j<4 else chest
        rotate(q,j,stopj,frame@spin(amount*pitch,amount*yaw,amount*bank)@transpose(frame))
    lag=peak(u,-54,-17+8*heavy,9+8*heavy)
    release=peak(u,-8+6*heavy,18+9*heavy,75+7*heavy)
    # The hands sweep on different planes. The heavier weapon trails longer.
    limb(q,37,gate*(24*coil-21*drive+18*follow),gate*(-(34+9*heavy)*lag+31*release-15*stop),gate*(-29*coil+24*drive-22*follow))
    if s=='dual':
        limb(q,14,gate*(-26*coil+18*drive-30*follow),gate*(22*coil+30*drive-39*follow),gate*(-22*coil+27*drive-21*follow))
    else:
        limb(q,14,gate*(-9*coil+14*follow),gate*(-23*coil+28*drive-12*follow),gate*(12*coil-14*drive+14*follow))
    # Keep the cutting radius through the original working point while
    # letting the new back-swing and follow-through travel their own arcs.
    # A timed counter-rotation stops the torso from dragging the blade low.
    through=peak(u,-36,0,42)
    limb(q,37,through*(14-6*heavy),through*(-31+25*heavy),through*(-26+5*heavy))
    cast=peak(u,-121,-76,-35)-peak(u,43,74,118)
    limb(q,37,gate*(44 if s=="dual" else 30)*cast,gate*13*cast,gate*15*cast)
    # A small hip shift against the centrifugal load, with feet in place.
    across=mul(chest,np.c_[.045*(drive-follow),-.035*(coil+follow),.058*drive])*gate[:,None]
    support_shift(q,h,across)
def flight(s,slot,q,h,c,it):
    # The same cycle is shared by the continuous take and the three phases.
    # Start/finish blend into it before the seams, never after the cut.
    t0,p0,q0,_,_=get('B',name(s,'Y'),'atk_flurry_loop')
    n=len(h);x=np.arange(n,dtype=float)
    loop=slot.endswith('_loop');start=slot.endswith('_start')
    finish=slot.endswith('_finish')
    u=x-(0 if loop or finish else 132)
    env=np.ones(n)
    if not (loop or finish):env*=smoothstep((u+68)/42)
    if not (start or loop):env*=1-smoothstep((u-2)/41)
    # Periodic seam in world rotations, using samples from both sides.
    theta=u*np.pi/32
    clock=u-.95*np.sin(theta*2)-1.45*np.sin(theta)
    phase=clock%64
    v=quat(q0)
    old=matrix(gather(v,phase))
    # Close the residual wrist and knee offset near the loop boundary.
    error=R.from_matrix((q0[0]@transpose(q0[-1]))).as_rotvec()
    offset=smoothstep((phase-48)/16)-smoothstep((16-phase)/16)
    correction=R.from_rotvec((.5*offset[:,None,None]*error).reshape(-1,3)).as_matrix().reshape(old.shape)
    old=correction@old
    # Bank the roll axis toward the direction of travel. A compact kick
    # exchanges with an extended shoulder as each blade passes the target.
    bank=spin(5*np.cos(theta),-21+8*np.sin(theta),-26+7*np.cos(theta))
    rotate(old,1,N,bank)
    for d,j in [(1,14),(-1,37)]:
        sweep=d*np.sin(theta-.65)
        limb(old,j,17*sweep,16*d*np.cos(theta-.4),d*(19+22*sweep))
        a=7 if d==1 else 30
        frame=old[:,1]
        rotate(old,a,a+4,frame@spin(-20-26*sweep,15*d*np.cos(theta),9*d+12*np.sin(theta))@transpose(frame))
    # Blend local frames so that the shoulder, forearm and hand stay connected.
    source=quat(unpack_q(q));target=quat(unpack_q(old))
    mid=np.argmax(env>.52)
    target=signfix(target);source=signfix(source)
    target*=np.where(np.sum(source[mid]*target[mid],axis=-1,keepdims=True)<0,-1,1)
    # Resolve the independent descent branch at its own midpoint.
    if not (loop or start):
        i=np.argmin(abs(u-23))
        target[u>0]*=np.where(np.sum(source[i]*target[i],axis=-1,keepdims=True)<0,-1,1)
    q[:]=world(matrix(mix(source,target,env)))
    # Ballistic apex and a stylised sustaining impulse on additional turns.
    # Work at the centre of mass instead of forcing the hips onto the path.
    temp={k:v.copy() for k,v in it.items()}
    mount(q,h,temp,c)
    center=barycenter(fk(q,h),temp)
    z0=0 if loop or finish else .61
    path=np.c_[.10*np.sin(theta),2.13+.088*np.cos(theta),z0+.495*u/64+.05*(1-np.cos(theta))]
    h+=env[:,None]*(path-center)
    if not (start or loop):
        land=peak(u,18,47,89)
        snap=peak(u,26,41,57)-peak(u,43,61,86)
        limb(q,37,-12*land+10*snap,14*land-13*snap,16*land-15*snap)
        limb(q,14,-14*land,16*land,6*land)
        # The checking blade releases a fraction of a beat behind the cut.
        # This leads its return with the shoulder, keeping the elbow and
        # wrist in their own frames as the torso comes upright.
        late=peak(u,8,28,48)
        shoulder=quat(q[:,12])
        travel=matrix(gather(shoulder,np.clip(x-2.4*late,0,n-1)))
        rotate(q,12,30,travel@transpose(q[:,12]))
    if not (loop or finish):
        spring=peak(u,-127,-92,-60)
        limb(q,37,22*spring,-33*spring,15*spring)
        limb(q,14,-18*spring,-14*spring,31*spring)
def load_y(s,slot):
    t,p,q,it,c=deepcopy(get('B',name(s,'Y'),slot))
    h=p[:,1].copy()
    for k,v in it.items():
        j=14 if side(k)==1 else 37
        v[:,3:7]=quat(transpose(q[:,j])@matrix(v[:,3:7]))
    return t,h,q,it,c
def action(s,slot):
    if slot in PHASES:return rush(s,slot)
    source=STANCES.get(slot,slot)
    t,h,q,it,c=load_y(s,source)
    if s in BLADES:
        reverse=c['grip']=='reverse' or slot in STANCES.values()
        c['hold']='R' if reverse else 'F'
        for k in it:c['turns'][k]=[int(reverse)]*len(h)
        if source in STANCES.values():
            if source!=slot:c['id']+='_forward'
            prep=source=='adv_watch'
            c['label']=('雙持' if s=='dual' else '短刃')+'・'+('反手' if reverse else '正手')+('預備' if prep else '待機')
            for j,d in [(14,1),(37,-1)]:
                if j==14 and len(it)==1:continue
                scale=np.ones(len(h))*(1 if prep else .67)
                limb(q,j,(-16 if prep else 9)*scale,(-13 if reverse else 18)*d*scale,(17 if reverse else -12)*d*scale)
    else:c['hold']='R'
    if slot in ('atk_spin','atk_charged_spin'):turn_cut(s,q,h,c)
    if slot=='atk_flurry':
        # A one-shot is exactly launch plus the diving finish.
        _,h1,q1,_,_=action(s,'atk_flurry_start')
        _,h2,q2,_,_=action(s,'atk_flurry_finish')
        h=np.vstack((h1[:-1],h2+h1[-1]-h2[0]))
        q=np.vstack((q1[:-1],q2))
    elif slot.startswith('atk_flurry'):flight(s,slot,q,h,c,it)
    if slot in ('atk_flurry_start','atk_flurry_finish'):
        # Reconstruct the original 30 Hz pose knots with shared tangents
        # across the air interval. Leave the ground and impact keys alone.
        from scipy.interpolate import CubicSpline
        f=np.arange(len(q))
        a,b=(44,88) if slot.endswith('start') else (12,48)
        weight=smoothstep(np.minimum(f-a,b-f)/6)
        l=signfix(quat(unpack_q(q)))
        def curve(v):
            section=CubicSpline(f[::4],v[::4],axis=0)(f)
            return mix(v,section,weight)
        q[:]=world(matrix(curve(l)))
        h[:]=curve(h)
    mount(q,h,it,c)
    if s=='dual' and slot!='atk_flurry':
        protect=np.ones(len(h))
        for ix in c['event'].get('accents',{}).values():
            protect*=smoothstep((abs(np.arange(len(h))-ix)-18)/22)
        if slot.endswith('flurry_finish'):protect*=smoothstep(np.arange(len(h))/25)
        open_lane(q,h,it,protect)
    return finish(t,q,h,it,c,slot)

from rush import rush

def open_lane(q,h,it,protect):
    # Find a broad shoulder arc around an obstruction. Work on the load and
    # release only, leaving the active attack and wrist angles independent.
    from scipy.ndimage import maximum_filter1d
    p=fk(q,h)
    def hits():
        from audit_z import dense
        return contact.check(*[list(contact.bounds(k,dense(v[:,:3]),matrix(dense(signfix(v[:,3:7]))))) for k,v in it.items()])
    bad=hits()
    if not bad.any():return
    # Extend the ends by constant poses so that a grip held into a new
    # stance has as much room to open as one made during a roll.
    pad=45
    ext=lambda x:np.pad(x,[(pad,pad)]+[(0,0)]*(x.ndim-1),mode='edge')
    xx=ext(q);pp=ext(p);tools={k:ext(v) for k,v in it.items()}
    mask=bad[::2].copy();mask[1:]|=bad[1::2];mask[:-1]|=bad[1::2]
    local=gauss(maximum_filter1d(mask.astype(float),51),7)*protect
    # Keep the active hand on its original line. Let the checking arm
    # move to the other side of the working plane.
    k=list(it)[1];v=it[k];root=p[:,12]
    old=v.copy();oldq=q[:,12:30].copy();frame=q[:,4]
    for amount in [12,22,34,48,64]:
        for pitch,yaw,roll in [(0,1,0),(0,0,-1),(-1,0,0),(0,1,-.75),(1,0,0),(0,0,1),(0,-1,0),(-.8,.6,0)]:
            a=amount*local
            turn=frame@spin(pitch*a,yaw*a,roll*a)@transpose(frame)
            v[:,:3]=root+mul(turn,old[:,:3]-root)
            v[:,3:7]=quat(turn@matrix(old[:,3:7]))
            if not hits().any():
                q[:,12:30]=turn[:,None]@oldq
                return
    v[:]=old
    capsule_clear(xx,pp,tools,ext(protect))
    q[:]=xx[pad:-pad]
    for k,v in it.items():v[:]=tools[k][pad:-pad]

from functools import lru_cache
from axial import distribute
@lru_cache(None)
def carry_twist():
    # Solve across launch and landing together. A full equivalent turn
    # belongs to the upper arm or forearm when the wrist would wind up.
    _,h,q,_,_=action('dual','atk_flurry')
    source=q.copy()
    for j in (14,37):distribute(q,j,'atk_flurry')
    assert norm(fk(source,h)-fk(q,h)).max()<1e-6
    return transpose(source)@q
def bake_action(s,slot):
    t,h,q,it,c=action(s,slot)
    if slot.startswith('atk_flurry'):
        offset=carry_twist()
        if slot.endswith('loop'):
            # Continue the same local rates at both ends of every turn.
            i=np.arange(len(q));d=np.minimum(i,len(q)-1-i)
            u=np.where(i<=32,i,i-64)
            r=offset[132+u]
            w=smoothstep((d-4)/19)
            offset=blend(r,np.broadcast_to(offset[132],r.shape),w)
        elif slot.endswith('start'):offset=offset[:133]
        elif slot.endswith('finish'):offset=offset[132:]
        for j in [12,13,35,36]:q[:,j]=q[:,j]@offset[:,j]
    return t,h,q,it,c
