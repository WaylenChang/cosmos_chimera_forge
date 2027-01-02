"""F study. Retarget the CC0 takes and selected film intervals from source.
D contributes dispatch data only. No older combat pose bank is sampled.
"""
from poles_e import *
from poles_f_arm import unwind,plant_turn,reroute

FR=WORKP/'F'
REV.update(N=17,F=18)
CLIPS.update(hook='atk_unarmed_fist_sweep',coil='atk_harpoon_reel',
             rightJab='atk_dash_r',guard='wpn_unarmed_fist_idle',flare='atk_burst_target')
UPPER=[2,3,4,11,12,13,14,34,35,36,37]
RIGHT=[3,4,34,35,36,37]

def capture(f,k):
    if f in ('spear','banner') and k=='atk_front':return 'refn53'
    return capture_plan(f,k)

def layers(w,e,apply,t,u,v):
    f=w.family;k=e['route'];strike=bool(e['event'])
    long=f in ('spear','banner')
    flag=f=='banner'
    circle='whirlwind' in k
    lateral=circle or 'sweep' in k
    if not strike:
        # Keep the source pelvis, landing and head. Carry an appropriate
        # guard through the shoulders between the different leg takes.
        rest=k in ('adv_watch','adv_idle','wpn_idle')
        folded='roll' in k
        if folded:return
        guard=k.startswith('def_') or k=='wpn_block'
        z=.09+.09*np.sin(2*np.pi*u)
        if long:
            role='brace' if flag else 'stab'
            phase=.39+.07*np.cos(2*np.pi*u) if flag else .07+.038*np.sin(2*np.pi*u)
            strength=.27 if guard else .14 if flag else .18
        elif f=='staff':
            role='guard';phase=u;strength=.38 if rest else .26
        else:
            role='coil';phase=.5+z;strength=.22 if guard else .16
        apply(role,phase,np.full(len(u),strength),UPPER,f=='spear')
        return
    def layer(key,knots,weight,indices=UPPER,mirror=False):
        times,values=zip(*knots)
        apply(key,np.interp(v,times,values),weight,indices,mirror)
    if long:
        if lateral:
            layer('stab',[(-52,.04),(-19,.16),(8,.36),(40,.68)],
                  .23*bell(v,-61,-14,22),UPPER,True)
        else:
            # Recoil into a wider guide position, later on the heavier flag.
            delay=7 if flag else 0
            layer('brace' if flag else 'rest',[(-1,.13),(22+delay,.47),(57+delay,.84)],
                  (.30 if flag else .21)*bell(v,2,25+delay,61+delay))
            if k=='atk_dash':
                layer('run',[(-68,.06),(-24,.81)],.41*bell(v,-68,-38,-12),UPPER,True)
    elif f=='scythe':
        reap=k=='atk_reap'
        # The hook loads the working shoulder. The second half of Rope Pull
        # draws the left hand back while the right steers the inside edge.
        layer('hook',[(-40,.03),(-3,.64),(20,.96)],(.31 if reap else .16)*bell(v,-46,-9,17),RIGHT)
        layer('coil',[(-18,.49),(3,.58),(26,.89),(44,1.)],
              (.57 if reap else .25)*bell(v,-16,18,52))
    elif e['method']=='seal':
        layer('enter',[(-47,0),(-9,1)],.52*bell(v,-49,-17,0),RIGHT,True)
        layer('rightJab',[(-29,.08),(0,.4),(26,.85)],.60*bell(v,-32,-4,22),RIGHT)
        layer('flare',[(-16,.07),(8,.71)],.34*bell(v,-16,3,20),[3,4,34,35,36])
        layer('exit',[(5,.03),(42,.98)],.56*bell(v,4,21,47),RIGHT,True)
    else:
        layer('guard',[(-69,.06),(-12,.46),(45,.81)],.32*bell(v,-64,-25,5))
        layer('hook',[(-37,.07),(0,.65),(33,.98)],.25*bell(v,-31,0,29),UPPER,k.endswith(('_l','_left')))

def shape(w,k,e,c,quality):
    h,q,mid,m,st,op=c
    n=len(h);t=np.arange(n);hit=e['event'].get('tick',0);v=t-hit
    f=w.family;flag=f=='banner'
    if f in ('spear','banner'):
        # Anchor the butt in the left palm. Slide the guide instead of
        # sliding both hands in unison. Choke up only for a tuck or a turn.
        tail=w.ends[0]+(.080 if flag else .072)
        tuck=window(t,12,42,121,158) if 'roll' in k else 0.*t
        transverse='sweep' in k or 'whirlwind' in k
        change=window(v,-74,-41,22,77) if transverse else t*0.
        if k.startswith('def_') or k=='wpn_block':change=np.sin(np.pi*t/(n-1))**2
        rear=mix(np.full(n,tail),st[:,0],np.maximum(tuck,.61*change))
        gap=st[:,1]-st[:,0]
        if hit and not transverse:
            load=bell(v,-46,-23,0)
            push=bell(v,-27 if flag else -21,1,34 if flag else 27)
            catch=bell(v,3,28 if flag else 23,60)
            target=(.318 if flag else .328)+.057*load-(.132 if flag else .168)*push+.036*catch
            gap=mix(gap,target,window(v,-58,-23,30,65)*(1-tuck))
            if quality:
                mid[:,2]+=(.012*push-.023*load-.019*catch)*(1-tuck)
                mid[:,0]-=(.017 if flag else .032)*push
        st[:,0]=rear;st[:,1]=rear+gap
    if 'roll' in k and f in ('spear','banner','scythe'):
        # Across the back, lift the shaft as the shoulder finishes
        # turning and make room for the passing toe without slowing the roll.
        mid[:,1]+=.019*bell(t,91,104,120)
        if flag:
            # Clear both the streamer and the counterweight together.
            mid[:,1]+=.077*bell(t,42,60,79)
            st[:]-=(.058*bell(t,43,60,79))[:,None]
    if not hit:return
    if flag and k=='atk_sweep_l':
        mid[:]+=mul(q[:,4],[.057,0,.043])*bell(v,-55,-36,-13)[:,None]
    if f=='spear' and k=='atk_whirlwind_loop':
        mid[:]+=mul(q[:,4],[.038,.017,.063])*bell(t,8,31,50)[:,None]
    if f=='scythe':
        reap=k=='atk_reap'
        if capture(f,k)=='refn65':
            # Bring the high guard from the measured frame 53 into
            # the load. By frame 57 the blade has already come down.
            up=bell(v,-49,-27,1)
            mid[:,1]+=(.267 if reap else .168)*up
            m[:]=spin(-12*up,0,0)@m
        sweep=bell(v,-38,-7,14)
        draw=bell(v,0,23,58)
        side=-1 if k.endswith(('_l','_left')) else 1
        # The light blade comes in edge first. Roll around its pole after
        # contact, with a delayed sinking arc on the dedicated harvest.
        local=col(side*(.035*sweep-.054*draw),-.034*draw,.021*sweep-.036*draw)
        mid[:]+=mul(q[:,4],local)*(1 if reap else .41)
        m[:]=m@spin(0,(13*draw-8*sweep)*(1 if reap else .49),0)
    if f=='staff' and e['method']=='seal' and 'whirlwind' not in k:
        op[:]=window(v,-25,-6,10,35)
        # Carry the staff across the left side while the unarmed hand casts.
        mid[:]+=mul(q[:,4],col(.046*op,.017*op,-.015*op))

def palm(p,goal,opening,q):
    # Free palm spirals out from the shoulder, then returns along the grip.
    # A short gap before opening and after closing keeps both catches seated.
    arm=goal-p[:,35]
    direction=unit(mix(unit(arm),unit(mul(q[:,4],[-.41,.03,1.])),.60*opening))
    return p[:,35]+direction*mix(norm(arm),np.full(len(arm),.462),opening)[:,None]

def landing(w,k,z):
    h,q,o,m=z;t=np.arange(len(h))
    if k=='atk_dash':
        # Complete the run's airborne exchange before accepting the lunge.
        p,vs,y=support(z)
        amount=window(t,72,78,93,99)
        goals=[]
        for i,j in enumerate(feet):
            a=p[:,j].copy()
            if i==0:
                a[:,1]+=.081*bell(t,72,84,95)
            else:
                # Front shoe plants first. Settle into the loaded step and
                # preserve its orientation while the other leg swings through.
                stay=window(t,77,84,90,98)
                a[:,1]+=.022*bell(t,72,78,84)
                a+=((p[87,j]-p[:,j])*Z)*stay[:,None]
                q[:,j]=blend(q[:,j],np.repeat(q[87:88,j],len(t),axis=0),stay)
            goals.append(a)
        stepped(z,goals,amount)
    return z

def finish(w,k,z,c):
    h,q,o,m=z;t=np.arange(len(h));p=points(z)
    # Rotate the whole arm assembly around the shoulder chord to keep
    # the leading shoe and low point of the shaft apart through inversion.
    if 'roll' in k or k=='atk_jump':
        a=unit(p[:,12]-p[:,35]);base=p[:,12]
        active=window(t,86,98,112,129) if 'roll' in k else 0*t
        low=window(t,42,52,76,93) if 'roll' in k else window(t,147,159,177,189)
        angles=np.deg2rad(np.arange(-21,22,1))
        rot=arc(a,broadcast(angles,len(t)))
        tool=rot@m[:,None]
        orig=base[:,None]+mul(rot,(o-base)[:,None])
        floorMin=(tool[:,:,1]@w.hull.T).min(2)+orig[:,:,1]
        cost=24000*(.025-floorMin).clip(0)**2
        for j in (10,33):
            v=p[:,None,j]+.065*q[:,None,j,:,2]-orig
            axis=tool[:,:,:,1]
            d=norm(v-axis*dot(v,axis).clip(*w.ends)[:,:,None])
            cost+=7000*(.137-d).clip(0)**2
        turn=angle_path(cost,angles,np.maximum(active,low),1.45)
        turn=R.from_rotvec(a*turn[:,None]).as_matrix()
        for j in [12,35]:q[:,j:j+18]=turn[:,None]@q[:,j:j+18]
        o[:]=base+mul(turn,o-base);m[:]=turn@m
        # Small axial changes leave both hand centres fixed. The streamer
        # and the hooked edge extend away from the grip axis.
        if w.family in ('banner','scythe') and w.floor(z).min()<.009:
            angles=np.arange(-30,31,1)
            trial=m[:,None]@spin(0,angles,0)[None]
            y=(trial[:,:,1]@w.hull.T).min(2)+o[:,1,None]
            rotateBy=angle_path(28000*(.018-y).clip(0)**2,np.deg2rad(angles),low,1.5)
            m[:]=m@spin(0,np.rad2deg(rotateBy),0)
    return z

def configure(w):
    w.unwind=unwind;w.plant_turn=plant_turn;w.reroute=reroute
    w.finish=finish;w.landing=landing;w.clocks={'refn65':(-29,24)}

    w.layers=layers;w.shape=shape;w.capture=capture;w.palm=palm

if __name__=='__main__':
    phase_name,stem=sys.argv[1:]
    if phase_name=='audit':
        from poles_e_check import verify
        verify(stem,revision='F')
    else:build(stem,{'A':'N','B':'F'}[phase_name],configure)