"""Per-family staging and contact timing, with no pre-baked weapon performance."""
from motion_g import *
NEW['nio17']=(10,20)
def film(f,k):
    if f in ('spear','banner'):
        if k in ('adv_idle','wpn_idle','def_guard','def_block','wpn_block'):return 'nio17'
        if k=='atk_front' or k=='atk_dash':return 'refn53'
        if k.startswith('atk_sweep'):return 'nio18'
        if k.startswith('atk_jump') or k.endswith('rise'):return 'nio19'
        if 'whirlwind' in k or k=='def_parry':return 'nio40'
        if k.startswith('atk_roll'):return 'nio17'
    elif f=='staff':
        if k in ('def_guard','def_block','wpn_idle','adv_idle','adv_watch','def_parry'):return 'takeGuard'
        if k.startswith('atk_jump'):return 'takeJump'
        if k.startswith('atk_sweep') or k in ('atk_whirlwind_start','atk_dash','atk_roll','atk_whirlwind_loop'):return 'takeSweep'
    elif k in ('atk_reap','atk_dash','atk_whirlwind_finish','atk_sweep','atk_roll_backward'):return 'refn65'
    elif f=='scythe':
        if k in ('atk_whirlwind_start','atk_whirlwind_loop','atk_sweep_l','atk_sweep_r','atk_rise','atk_sneak_rise'):return 'high65'
        if k in ('adv_idle','def_guard','def_block','adv_watch'):return 'ready65'
def observe(f,k,t,v,q,mid,hit):
    key=film(f,k)
    if not key:return
    data,src=observation(key)
    start,end={'refn65':(-29,24),'nio18':(-42,-8),'nio19':(-43,18),'refn53':(-7,39),'nio40':(-48,-9),
               'nio17':(-52,-19),'takeSweep':(-43,-16),'takeJump':(-26,6),'takeGuard':(-1,1),'high65':(-33,6),'ready65':(-1,1)}[key]
    if not hit:start,end=0,t[-1]
    if k.endswith('_loop') and key=='takeSweep':start,end=-28,-11
    u=((v-start)/(end-start)).clip(0,1)
    z=interpolate(data,u*(len(data)-1));weight=window(v,start-6,start+4,end-3,end+6)*window(t,1,8,t[-1]-9,t[-1]-1)
    a=(z[:,13]+z[:,16]-z[:,11]-z[:,14])*.5
    mid[:,1]=mix(mid[:,1],.445+.68*a[:,1],.46*weight)
    mid[:,2]+=weight*np.clip(a[:,2]*.14,-.036,.036)
    for j,i,s in [(12,11,1),(35,14,-1)]:
        d=unit(z[:,i+1]-z[:,i])
        q[:,j]=blend(q[:,j],aim(q[:,j,:,0]*s,d)@q[:,j],weight*.38)
    return dict(**src,clock=np.interp(u,[0,1],src['seconds']).round(6).tolist(),weight=weight.round(6).tolist(),
                gains=dict(height=.46,depth=.14,elbow=.38))

def author(w,e):
    k=e['route'];f=w.family;flag=f=='banner';staff=f=='staff';reap=f=='scythe'
    long=f in ('spear','banner');spinTake='whirlwind' in k;sweep='sweep' in k
    h,q,p,records=motion_input(w,e)
    n=len(h);t=np.arange(n);u=t/(n-1);hit=e['event'].get('tick',0);v=t-hit
    hands=.5*(p[:,14]+p[:,37])
    mid=hands*[.62,.75,.34]+[0,.09,.295]
    side=-1 if k.endswith(('_l','_left')) else 1
    a=bell(v,-51,-24,0) if hit else 0*u
    b=bell(v,-25,0,26) if hit else 0*u
    d=bell(v,0,23,60) if hit else 0*u
    active=window(v,-72,-27,23,61) if hit else u*0.
    yaw=np.full(n,-49. if flag else -38. if long else -64.)
    pitch=17.+(19 if flag or staff else 0)+3*np.sin(2*np.pi*u)
    if k=='adv_watch':yaw+=24*np.sin(2*np.pi*u)
    if k.startswith('def_') or k=='wpn_block':
        yaw[:]=-80.;pitch=9+19*np.sin(np.pi*u)**2;mid[:,2]=.336+.089*np.sin(np.pi*u)**2
        if k=='def_parry':
            yaw+=26*bell(t,16,60,122)-17*bell(t,60,90,143);mid[:,0]+=.127*np.sin(2*np.pi*u)
    op=u*0.;span=.32+.035*a-.053*b+.04*d
    rear=u*0.+(w.ends[0]+(.08 if flag else .072) if long else .143 if reap else -.078)
    rollface=u*0.+(84 if reap else 0)
    if hit:
        if long and not sweep:
            yaw=mix(yaw,-13+10*b-13*a+9*d,active)
            pitch=mix(pitch,7+6*a-4*d,active)
            mid[:,2]+=b*.118-a*.066
            if e['method']=='release':op=window(v,-14,-4,7,23)
        else:
            yaw=mix(yaw,side*(-75+146*quint((v+34)/67)),active)
            pitch=mix(pitch,4+19*a+9*d if 'rise' not in k else -16*a+21*d,active)
            if reap:
                rollface+=-29*a+39*d
                rear+=-.136*a-.204*b+.036*d
            if staff:
                rear+=.12*(a-d)
                if e['method']=='seal':op=window(v,-23,-6,10,35)
            mid[:,0]+=side*.14*(d-a);mid[:,2]+=.065*b-.048*d
        twist=side*((-19*a+21*d) if not long or sweep else 6*(d-a))
        rot=spin(5*b-5*a,twist,side*4*a)
        for sl in (slice(2,7),slice(11,30),slice(34,None)):q[:,sl]=rot[:,None]@q[:,sl]
    if 'roll' in k:
        tuck=window(t,14,45,123,161)
        yaw=mix(yaw,(-180 if k.endswith(('_left','_right')) or k=='adv_roll' else -90)+u*0,tuck)
        pitch*=1-tuck;mid=mix(mid,mul(q[:,4],[0,.34,.29]),tuck)
        rear=mix(rear,u*0+sum(w.ends)/2-.161,tuck)
        rollface=mix(rollface,u*0+(180 if reap else 90 if flag else 0),tuck)
    q[:,0]=np.eye(3)
    st=np.column_stack((rear,rear+span))
    video=observe(f,k,t,v,q,mid,hit)
    return (h,q,mid,mount(vector(yaw,pitch),rollface),st,op),records,video

def burst(w,k,e,c):
    h,q,mid,m,st,op=c
    n=len(h);u=phase(n);t=np.arange(n);hit=e['event']['tick'];v=t-hit
    loop=k.endswith('_loop');first=k.endswith('_start')
    f=w.family;staff=f=='staff';flag=f=='banner'
    long=f in ('spear','banner')
    # Map each working beat to its own wind-up and crossing, preserving the dispatch event.
    if loop:
        beats=[hit,hit+49] if not long else [hit]
    elif first:
        beats=[64,131,hit] if staff else [64,hit,185] if not long else [hit]
    else:
        beats=[hit,137] if staff else [hit,146] if not long else [hit]
    e['beats']=beats
    amp=np.ones(n) if loop else window(t,-1,35,n-34,n)
    def strokes(dt,span):
        return [bell(t,b-span+dt,b+dt,b+span+dt) for b in beats]
    thrust=sum(strokes(0,24));draw=sum(strokes(-19,20))
    # The torso changes direction before the working end. Pitch and yaw have
    # different periods, so repeated diagonal and lateral blows draw a figure eight.
    phase0=2*np.pi*(t-hit)/(98 if loop else 128)
    if long:
        torso=16+16*thrust-10*draw
        yaw=-23-12*draw+4*thrust
        pitch=3.+6*draw+(5 if flag else 3)*np.sin(phase0)
        roll=0*u;gap=.332+.031*draw-(.146 if flag else .17)*thrust
        rear=w.ends[0]+(.08 if flag else .072)+u*0
        hand=col(.12-.057*thrust,-.067+.017*draw,.311+.099*thrust-.067*draw)
        op[:]=0
    else:
        phi=phase0 if staff else -phase0+.38
        torso=(29 if staff else 34)*np.sin(phi+(.46 if staff else -.44))
        yaw=-66+(24 if staff else 22)*np.sin(phi)
        pitch=(8+33*np.sin(phi*2+.1)) if staff else (10-26*np.sin(phi*2-.62))
        roll=0*u if staff else 82+27*np.sin(phi-.83)
        gap=.321+.048*np.cos(phi*2+.4)
        rear=(-.083+.092*np.cos(phi)) if staff else (.086+.113*np.sin(phi-.68))
        hand=col(.102*np.sin(phi),-.049+.099*np.sin(phi*2+.52),.346+.052*np.cos(phi*2))
        if staff:op[:]=window(v,-19,-6,8,28) if k.endswith('_finish') else 0.
        else:
            hand[:,2]-=.075*sum(strokes(15,19));hand[:,1]+=.062*draw
            roll+=12*sum(strokes(16,20))
    if not loop:
        torso*=amp
    # Solve the rib cage first. Avoid stacking a previous turn on the new sweep.
    heading=np.rad2deg(np.arctan2(q[:,4,0,2],q[:,4,2,2]))
    rot=spin(4*thrust,torso-heading,3*np.sin(phase0))
    for sl in (slice(2,7),slice(11,30),slice(34,None)):q[:,sl]=rot[:,None]@q[:,sl]
    hip=spin(0,.24*torso,0);q[:,1]=hip@q[:,1]
    center=points((h,q,None,None))[:,[12,35]].mean(1)-h
    mid[:]=.84*(center+mul(q[:,4],hand))+.16*mid
    m[:]=q[:,4]@mount(vector(yaw,pitch),roll)
    st[:,0]=rear;st[:,1]=rear+gap
    if long:
        tip=vector(u*0+(-2 if flag else 1),u*0+(5 if flag else 2))
        m[:]=aim(m[:,:,1],unit(mix(m[:,:,1],tip,thrust)))@m
def shape(w,k,e,c,quality):
    f=w.family;flag=f=='banner'
    h,q,mid,m,st,op=c;n=len(h);t=np.arange(n)
    if 'whirlwind' in k:
        if k!='atk_whirlwind':burst(w,k,e,c)
        return
    hit=e['event'].get('tick',0);v=t-hit
    if 'roll' in k:
        mid[:,1]+=.023*bell(t,91,104,120)
        if flag:
            mid[:,1]+=.077*bell(t,42,60,79)
            st[:]-=(.058*bell(t,43,60,79))[:,None]
    if f in ('spear','banner'):
        gap=st[:,1]-st[:,0]
        if hit and 'sweep' not in k:
            snap=bell(v,-26 if flag else -22,1,31 if flag else 25)
            load=bell(v,-48,-23,0)
            target=(.328 if flag else .342)+.057*load-(.14 if flag else .171)*snap+.032*bell(v,4,23,55)
            gap=mix(gap,target,window(v,-56,-23,30,62))
            mid[:,2]+=.021*snap-.018*load
            mid[:,0]-=(.021 if flag else .037)*snap
        st[:,1]=st[:,0]+gap
    if f=='scythe' and hit:
        pull=bell(v,0,22,57);high=bell(v,-48,-29,2)
        scale=1. if k=='atk_reap' else .59
        mid[:,1]+=scale*(.246*high-.054*pull)
        mid[:]+=mul(q[:,4],col(-.047*pull,0*pull,-.052*pull))*scale
        m[:]=spin(-12*high,0,0)@m@spin(0,(15*pull-7*high)*scale,0)
    if f=='staff' and hit and e['method']=='seal':
        mid[:]+=mul(q[:,4],col(.048*op,.02*op,-.018*op))

