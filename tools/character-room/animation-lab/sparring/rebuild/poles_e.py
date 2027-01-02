"""E source rebuild. Use D's gameplay clocks and labels only, never its pose data."""
from poles_e_sources import *
from poles_d import follow_hand,write_event
from copy import deepcopy
from collections import defaultdict
STAGE={'A':'M','B':'E'}
REV={'M':15,'E':16}
def interpolate(v,u):
    return np.stack([np.interp(u,np.arange(len(v)),x) for x in v.reshape(len(v),-1).T],1).reshape((len(u),)+v.shape[1:])
def vector(yaw,pitch):
    return spin(-pitch,yaw,0)[:,:,2]
def mount(axis,roll):
    x=unit(np.cross(np.array([0,1.,0]),axis))
    return np.stack([x,axis,np.cross(x,axis)],axis=2)@spin(0,roll,0)
def reshape(k,t,n,hit,key):
    if not hit:
        return (t/(n-1)*{'adv_run':3,'adv_walk':1,'adv_sneak':1}.get(k,1))%1 if k=='adv_run' else t/(n-1)
    mark={'stab':.335,'combo':.397,'spin':.524,'jab':.475}[key]
    duration=tracks(key)[2]['seconds']*120
    start=max(0,hit-min(92,mark*duration*1.23))
    end=min(n-1,hit+(1-mark)*duration)
    return np.interp(t,[start,hit,end],[0,mark,1])
def phase_body(w,e):
    k=e['route'];n=e['frames'];t=np.arange(n);u=t/(n-1);f=w.family
    hit=e['event'].get('tick',0);v=t-hit
    key=source_plan(f,k);clock=reshape(k,t,n,hit,key)
    mirror=key in ('stab','combo','run','jab','cast') or k.endswith('_right') or k=='atk_sweep_r'
    isroll='roll' in k;isjump='jump' in k;turn='whirlwind' in k
    if k.startswith('adv_roll'):clock=np.interp(t,[25,151,187],[0,.77,1])
    if k.startswith('adv_jump'):clock=np.interp(t,[94,171,207],[0,.696,1])
    if key=='hit':clock=np.interp(t,[24,99],[0,1])
    if key=='block' and k=='def_guard':clock=.514+.042*np.sin(u*2*np.pi)
    h,q,p=evaluate_source(key,clock,mirror)
    h[:,1]+=.83
    stamps=[dict(**tracks(key)[2],key=key,mirrored=mirror,weight='base',clock=(clock*tracks(key)[2]['seconds']).round(5).tolist())]
    def apply(name,progress,weight,indices=range(1,53),flip=True,travel=False):
        nonlocal h
        a,b,c=evaluate_source(name,progress,flip)
        indices=list(indices)
        interpolate_pose=passage if hasattr(w,'layers') and k in ('atk_reap','atk_rise','atk_sneak_rise') else blend
        q[:,indices]=interpolate_pose(q[:,indices],b[:,indices],weight)
        p[:,indices]=mix(p[:,indices],c[:,indices],weight)
        if travel:h=mix(h,a+[0,.83,0],weight)
        stamps.append(dict(**tracks(name)[2],key=name,mirrored=flip,weight=weight.round(5).tolist(),
             nodes=indices,clock=(progress*tracks(name)[2]['seconds']).round(5).tolist()))
    if key=='rest' and f in ('scythe','staff'):
        src='spin' if f=='scythe' else 'combo'
        apply(src,.08+.046*np.sin(u*2*np.pi),np.full(n,.77 if f=='scythe' else .61),flip=f=='staff')
    if key in ('walk','sneak','crouch','leap','hit','roll'):
        apply('rest',u,.68*np.ones(n),[11,12,13,14,34,35,36,37],False)
    if k=='def_parry' or k=='hit_side':
        apply('left' if f in ('spear','staff') else 'right',u,.67*np.sin(u*np.pi)**2,range(1,11),False)
    if hit and f=='staff' and e['method']=='seal':
        apply('cast',np.clip((v+29)/57,0,1),.63*bell(v,-39,2,43),[3,4,5,6,34,35,36,37],False)
        apply('punch',np.clip((v+21)/67,0,1),.65*bell(v,-24,1,27),[34,35,36,37],False)
    if hit and f=='scythe' and k=='atk_reap':
        apply('left',np.clip((v+52)/102,0,1),.65*bell(v,-59,3,53),[1,7,8,9,10,30,31,32,33],False)
    if hasattr(w,'layers'):w.layers(w,e,apply,t,u,v)
    if e.get('entry'):
        # Keep the entire run-in, roll or takeoff from the matching source,
        # including its follow-through past the shared branch.
        parent=next(a for a in w.templates.values() if a['id']==e['entry'][0])
        base=phase_body(w,parent)
        stop=e['entry'][2]*4
        to=149 if isroll else 115 if isjump else stop+32
        z=1-quint((t-stop)/max(1,to-stop))
        j=np.minimum(t,len(base[0])-1)
        start=base[0][min(to,len(base[0])-1)]*Z
        h+=start
        q=blend(q,base[1][j],z);p=mix(p,base[2][j],z);h=mix(h,base[0][j],z)
        stamps.append(dict(entry=parent['route'],weight=z.round(5).tolist(),key='entry'))
        if isjump or isroll:
            q[:,[1,7,8,9,10,30,31,32,33]]=base[1][j][:,[1,7,8,9,10,30,31,32,33]]
            h=base[0][j].copy()
    if not hit:
        if isroll:
            angle={'adv_roll':90,'adv_roll_right':-90,'adv_roll_backward':180,'adv_roll_forward':0}[k]
            orient=spin(0,angle*window(t,1,37,141,193),0)
            q[:,1:]=orient[:,None]@q[:,1:]
            p=mul(orient[:,None],p)
            travel=(h[:,2]-h[0,2])/max(.01,h[-1,2]-h[0,2])
            h[:,[0,2]]=(travel[:,None]*mul(spin(0,angle,0),[0,0,2.12]))[:,[0,2]]
        if isjump:
            delta={'adv_jump_left':[.64,0,0],'adv_jump_right':[-.64,0,0],'adv_jump_backward':[0,0,-.66],'adv_jump':[0,0,.87]}[k]
            h+=quint((t-78)/115)[:,None]*delta
        if k in ('adv_run','adv_walk','adv_sneak'):
            h[:,2]+=u*{'adv_run':4.48,'adv_walk':1.16,'adv_sneak':.66}[k]
    if turn:
        # The performer spins the staff. Add the stepping turn to align the
        # repeated start and finish branch with the same working side.
        period=w.templates['atk_whirlwind_loop']['frames']-1
        if k=='atk_whirlwind_loop':cycles=u
        elif k=='atk_whirlwind':
            begin=w.templates['atk_whirlwind_start']['frames']-1
            end=n-w.templates['atk_whirlwind_finish']['frames']
            cycles=np.clip((t-begin)/period,0,(end-begin)/period)
        else:cycles=0*u
        rot=spin(0,360*cycles*(-1 if f in ('scythe','spear') else 1),0)
        q[:,1:]=rot[:,None]@q[:,1:];p=mul(rot[:,None],p)
    return h,q,p,stamps

def author(w,e):
    k=e['route'];n=e['frames'];t=np.arange(n);u=t/(n-1);f=w.family
    h,q,p,stamps=phase_body(w,e)
    hit=e['event'].get('tick',0);v=t-hit
    flag=f=='banner';long=f in ('spear','banner')
    scythe=f=='scythe';staff=f=='staff'
    side=-1 if k.endswith(('_l','_left')) else 1
    roll='roll' in k;air='jump' in k;sweep='sweep' in k;spinTake='whirlwind' in k
    role=stamps[0]['key'];phase=np.asarray(stamps[0]['clock'])/stamps[0]['seconds']
    # Carry follows the measured palm centre, even for a non-weapon stride.
    hands=(p[:,14]+p[:,37])*.5
    mid=hands.copy()
    mid[:,0]=.69*hands[:,0]
    mid[:,1]=.78*hands[:,1]+.087
    mid[:,2]=.28+.38*hands[:,2]
    direction=unit(p[:,37]-p[:,14])
    yaw={'spear':-31,'banner':-47,'scythe':-70,'staff':-54}[f]+4*np.sin(u*np.pi*2)
    tilt={'spear':14,'banner':38,'scythe':26,'staff':47}[f]+2*np.sin(u*np.pi*2)
    reach=.5-.5*np.cos(2*np.pi*u)
    openHand=0*u;station=0*u
    start=w.ends[0]
    span=np.clip(.18+.43*norm(p[:,37]-p[:,14]),.26,.43)
    rear=np.full(n,{'spear':-.064,'banner':-.055,'scythe':.16,'staff':-.075}[f])
    rollFace=0*u+(88 if scythe else 0)
    if k=='adv_watch':
        yaw+=22*np.sin(2*np.pi*u);tilt+=15*reach
        q[:,5:7]=spin(0,26*np.sin(u*np.pi*2),0)[:,None]@q[:,5:7]
    if k=='adv_run':
        yaw[:]=-36;tilt[:]=24 if flag else 14
    if k.startswith('def_') or k=='wpn_block':
        yaw[:]=-82;tilt=11+18*reach
        mid[:,2]=.325+.10*reach
        mid[:,1]=np.clip(hands[:,1]*.81,.18,.62)
        span[:]=.39
        if k=='def_parry':
            yaw+=side*(39*bell(t,15,61,127)-23*bell(t,60,88,148))
            tilt+=18*reach;mid[:,0]+=.19*np.sin(u*2*np.pi)
    if k.startswith('hit'):
        yaw+=(-38 if k=='hit_side' else 17)*bell(t,18,49,112)
        mid[:,2]+=.06*bell(t,26,50,91)
    attack=window(v,-78,-32,19,68) if hit else 0*u
    if e.get('entry'):attack*=quint((t-e['entry'][2]*4)/28)
    cast=None
    if hit:
        snap=bell(v,-26,0,29);loadup=bell(v,-66,-27,0);pull=bell(v,0,19,56)
        if long:
            end=.08 if flag else .072
            feed=window(v,-65,-14,14,62)*attack
            rear=mix(rear,0*u+start+end,feed)
            span=mix(span,.345+.045*loadup-.169*snap+.018*pull,attack)
            if k.endswith('_left'):span=np.minimum(span,.318)
            desired=unit(.77*direction+np.array([0,0,.85]))
            yaw=mix(yaw,np.rad2deg(np.arctan2(desired[:,0],desired[:,2]))*(1-snap)+side*7*pull,attack)
            tilt=mix(tilt,4+8*loadup-6*pull+6*direction[:,1],attack)
            mid[:,2]=mix(mid[:,2],np.clip(.26+.42*hands[:,2]+.096*snap-.076*loadup,.235,.558),attack)
            mid[:,0]=mix(mid[:,0],.55*hands[:,0]+.035*snap,attack)
            mid[:,1]=mix(mid[:,1],.19+.48*hands[:,1]+.04*snap,attack)
            if e['method']=='release':openHand=window(v,-12,-3,6,20) if flag else window(v,-19,-4,8,24)
        if sweep or spinTake or scythe or staff:
            delay=5 if flag else 0
            angle=side*(-74+151*quint((v+38-delay)/76))
            if spinTake:
                angle=side*(np.sin((phase-.5)*np.pi*2)*45-15)
            if scythe:
                reap=k=='atk_reap'
                angle=side*(-76+109*quint((v+43)/58)+49*quint((v-3)/29))
                if spinTake:angle=side*(-77+138*phase)
                rollFace=side*(77-35*loadup+(54 if reap else 31)*pull)
                rear-=attack*(.166*loadup+.235*snap-.061*pull)
            if staff:
                rear+=.16*attack*(loadup-pull)
                if e['method']=='seal':openHand=window(v,-22,-5,10,32)
            if not long:
                span=mix(span,.32+.09*loadup-.065*snap+.1*pull,attack)
                mid[:,2]=mix(mid[:,2],.34+.23*hands[:,2]+.062*snap-(.185 if k=='atk_reap' else .067)*pull,attack)
            mid[:,0]=mix(mid[:,0],.42*hands[:,0]+.19*np.sin(np.deg2rad(angle)),attack)
            targetPitch=(22*loadup+4*snap+13*pull) if scythe else (14*loadup+4*snap+12*pull)
            if 'rise' in k:targetPitch=4-19*loadup+19*pull
            if air:targetPitch+=15*loadup-14*snap
            yaw=mix(yaw,angle+12*direction[:,0],attack);tilt=mix(tilt,targetPitch+8*direction[:,1],attack)
        # Chest leads the blade into a sweep, hips remain on the source feet.
        twist=side*(-16*loadup+22*pull) if sweep or scythe or staff else 5*side*(pull-loadup)
        upper=spin(4*snap-6*loadup,twist,side*4*loadup)
        q[:,2:7]=upper[:,None]@q[:,2:7]
        q[:,11:30]=upper[:,None]@q[:,11:30];q[:,34:]=upper[:,None]@q[:,34:]
        take=getattr(w,'capture',capture_plan)(f,k)
        if take:
            a,cast=measured(take)
            t0,t1={'refn65':(0,38),'refn53':(-7,39),'nio18':(-42,-8),'nio19':(-43,18)}[take]
            t0,t1=getattr(w,'clocks',{}).get(take,(t0,t1))
            z=((v-t0)/(t1-t0)).clip(0,1)
            body=interpolate(a,z*(len(a)-1))
            weight=window(v,t0-10,t0+6,t1-3,t1+10)*window(t,1,10,n-12,n-2)
            measuredHand=(body[:,13]+body[:,16])/2-(body[:,11]+body[:,14])/2
            mid[:,1]=mix(mid[:,1],.445+.73*measuredHand[:,1],weight*.74)
            mid[:,2]+=weight*np.clip(measuredHand[:,2]*.16,-.057,.057)
            for j,i,s in [(12,11,1),(35,14,-1)]:
                direction=unit(body[:,i+1]-body[:,i])
                rot=aim(s*q[:,j,:,0],direction)@q[:,j]
                q[:,j]=blend(q[:,j],rot,.54*weight)
            cast=dict(**cast,clock=mix(np.full(n,cast['seconds'][0]),np.full(n,cast['seconds'][1]),z).round(5).tolist(),weight=weight.round(5).tolist())
    if roll:
        a=window(t,14,45,123,161)
        angle=90 if k.endswith(('_left','_right')) or k=='adv_roll' else 0
        normal=mul(spin(0,angle,0),[-1,0,0])
        yaw=mix(yaw,np.full(n,-90.-angle),a);tilt=mix(tilt,0*u,a)
        mid=mix(mid,mul(q[:,4],[0,.34,.29]),a)
        rear=mix(rear,np.full(n,(w.ends[0]+w.ends[1])*.5-.161),a)
        span=mix(span,np.full(n,.322),a)
        rollFace=mix(rollFace,np.full(n,180 if scythe else 90 if flag else 0),a)
    # Prevent accidental hand crossover while preserving guide travel.
    rear=rear.clip(start+.058,w.ends[1]-.52)
    mid[:,2]=np.where((t<160)&roll,mid[:,2],mid[:,2].clip(.22,.56))
    axis=vector(yaw,tilt)
    m=mount(axis,rollFace)
    q[:,0]=np.eye(3)
    st=np.stack([rear,rear+span],1)
    # Root-relative controls separate foot travel from the animated grip.
    return (h,q,mid,m,st,openHand),stamps,cast


def passage(a,b,u):
    # Anchor the relative quaternion at the midpoint of the transfer, then
    # unwrap toward both ends. Per-frame shortest paths can change sides.
    d=b@transpose(a)
    qr=R.from_matrix(d.reshape(-1,3,3)).as_quat().reshape((*d.shape[:-2],4))
    signs=np.cumprod(np.where(dot(qr[1:],qr[:-1])<0.,-1.,1.),axis=0)
    qr[1:]*=signs[...,None]
    qr*=np.where(qr[np.argmin(abs(u-.5)),...,3:]<0,-1,1)
    angle=2*np.arctan2(norm(qr[...,:3]),qr[...,3])
    vector=unit(qr[...,:3])*angle[...,None]
    v=mix(np.zeros_like(vector),vector,u)
    return R.from_rotvec(v.reshape(-1,3)).as_matrix().reshape(a.shape)@a

def joint_continuity(x,weight):
    h,q,o,m=x;p=points(x)
    for j,s in HANDS:
        base=p[:,j-2];end=p[:,j]
        u=unit(end-base);elbow=p[:,j-1]
        center=base+dot(elbow-base,u)[:,None]*u
        radius=norm(elbow-center)
        pole=unit(elbow-center)
        mag=section(pole[1:],pole[:-1])
        if mag.max()<10:continue
        guide=project(mul(q[:,4],[s*.82,-.78,-.27]),u)
        # Transport the measured bend plane on the arm's swivel circle.
        ref=np.arctan2(dot(u[1:],np.cross(guide[1:],mul(aim(u[:-1],u[1:]),guide[:-1]))),dot(guide[1:],mul(aim(u[:-1],u[1:]),guide[:-1])))
        guide=rotate(u,guide,np.cumsum(np.r_[0.,ref]))
        angle=np.unwrap(np.arctan2(dot(u,np.cross(guide,pole)),dot(guide,pole)))
        active=filtered(maximum_filter1d(quint((np.r_[mag,0]-8)/17),15),2.)*weight
        theta=mix(angle,filtered(angle,3.25),active)
        target=center+radius[:,None]*rotate(u,guide,theta)
        lower=unit(end-target);upper=unit(target-base)
        for k,vec in [(j-2,upper),(j-1,lower)]:
            new=aim(q[:,k,:,0]*s,vec)@q[:,k]
            keep=median_smooth(new,2.5)
            aligned=aim(keep[:,:,0]*s,vec)@keep
            q[:,k]=blend(new,aligned,active)
    return x

def support_fit(x,k):
    h,q,o,m=x
    n=len(h);t=np.arange(n);fade=window(t,1,9,n-10,n-2)
    if 'jump' in k:
        # Meet the floor on the extending leg. The impact must precede the
        # deepest loaded stance, including the end of a jumping attack.
        p,vs,y=support(x)
        active=window(t,156,171,194,215)
        settle=.784-.097*quint((t-172)/18)
        rise=active*(settle-h[:,1])
        h[:,1]+=rise;o[:,1]+=rise
        stepped(x,[p[:,j].copy() for j in feet],active)
    if k in ('atk_rise','atk_sneak_rise'):
        # Step out of the deep stance before the strike. A grounded foot
        # cannot follow an in-place capture to a different world endpoint.
        p,vs,y=support(x)
        first=int(np.argmax(y[57]))
        goals=[]
        lean=0*h
        for i,j in enumerate(feet):
            begin,finish=(45,77) if i==first else (88,119)
            lift=bell(t,begin,(begin+finish)//2,finish)
            supportLine=(p[:,41-j]-p[:,j])*Z
            lean+=.069*unit(supportLine)*window(t,begin-15,begin-1,finish-9,finish+1)[:,None]
            goals.append(p[:,j]+col(0,.091*lift,0))
        h+=lean;o+=lean
        stepped(x,goals,window(t,29,44,115,129))
    if k in ('atk_whirlwind','atk_whirlwind_loop'):
        # Swing each foot while its partner carries the load. The centre
        # reaches the planted side before the other toes leave the ground.
        p,vs,gaps=support(x)
        turns=np.unwrap(np.arctan2(q[:,1,0,2],q[:,1,2,2]))
        rate=filtered(np.gradient(turns),4)
        turn=fade*quint((abs(rate)-.016)/.028)
        phi=turns*2
        lean=mul(q[:,1],col(.058*np.sin(phi-.3),0,0))*turn[:,None]
        h+=lean;o+=lean
        goals=[]
        for idx,j in enumerate(feet):
            lift=quint((np.sin(phi-idx*np.pi)-.055)/.86)
            y=.0017+.105*lift
            goal=p[:,j].copy()
            goal[:,1]+=(y-gaps[:,idx])*turn
            goals.append(goal)
        stepped(x,goals,turn)
    for it in range(3):
        # Ankle correction alone cannot place the shoe if the knee reaches
        # full extension. First transport the whole body by the common slip.
        p,vs,y=support(x)
        mask=np.maximum(y[:-1],y[1:])<.0145
        both=mask.sum(1)
        speed=sum(slips(v)*mask[:,i,None] for i,v in enumerate(vs))/np.maximum(1,both)[:,None]
        correction=correct9(speed,8.*(both>0),z2,z2,.00018)
        common=limit9(correction,.115 if it==0 else .06)*fade[:,None]
        h+=common;o+=common
        p,vs,y=support(x);goals=[]
        for i,j in enumerate(feet):
            moveBy=correct9(slips(vs[i]),150.*mask[:,i],z2,z2,.000009)
            goals.append(p[:,j]+limit9(moveBy,.18 if not it else .079))
        stepped(x,goals,fade)
    return adjust_floor(x)

def carry(w,k,e,c):
    h,q,mid,m,st,op=c
    n=len(h);t=np.arange(n);chest=q[:,4]
    f=w.family;long=f in ('spear','banner')
    p=fk(q,h);center=(p[:,12]+p[:,35])*.5-h
    # Retain the gesture in the chest frame so the half turn, tuck and
    # rotation of the hips can carry a full length implement around the body.
    hit=e['event'].get('tick',0);v=t-hit
    strike=window(v,-63,-28,15,59) if hit else np.zeros(n)
    if e.get('entry'):strike*=quint((t-e['entry'][2]*4)/30)
    tuck=window(t,19,44,118,154) if 'roll' in k else t*0.
    spinTake='whirlwind' in k
    sweep='sweep' in k
    thrust=long and not sweep and not spinTake
    push=bell(v,-30,0,31)*strike
    draw=bell(v,-69,-29,0)*strike
    pull=bell(v,0,19,55)*strike
    face=m[:,:,1]
    # Hands stay ordered as the tool changes side. The chest supplies the
    # remaining turn. Keep the back of the shaft outside the lead shoulder.
    heading=np.rad2deg(np.arctan2(face[:,0],face[:,2]))
    pitch=np.rad2deg(np.arcsin(face[:,1].clip(-1,1)))
    if thrust:
        angle=mix(-64.+.38*(heading+40),-31.-8*draw+9*push,strike)
        angle-=9*tuck
        # Rotate into the line of attack, without moving the feet off their source.
        turn=np.rad2deg(np.arctan2(chest[:,0,2],chest[:,2,2]))
        yaw=np.clip(-angle-turn,-58.,58.)*strike
        rotateBy=spin(0,yaw,0)
        q[:,2:7]=rotateBy[:,None]@q[:,2:7]
        q[:,11:30]=rotateBy[:,None]@q[:,11:30];q[:,34:]=rotateBy[:,None]@q[:,34:]
        p=fk(q,h);center=(p[:,12]+p[:,35])*.5-h
        pitch=mix(pitch,6.-5.*pull+6.*draw+.22*pitch,strike)
    else:
        angle=np.clip(-70+.63*(heading+59),-119,-28.)
        if spinTake:angle=-72+25*np.sin(2*np.pi*t/(n-1)-.7)
    angle=mix(angle,-90+t*0.,tuck)
    pitch=mix(pitch,0*t,tuck)
    # Place the middle of the grip in a working plane normal to the tool,
    # starting at the shoulder line. Guide extension comes from sliding the
    # butt and not from arm scaling.
    height=np.clip(mid[:,1]-.411,-.238,.126)
    depth=.327+.36*(mid[:,2]-.335)+.044*push
    lateral=mid[:,0]*.39
    if thrust:
        depth=mix(depth,.298+.095*push-.061*draw+.036*op,strike)
        lateral=mix(lateral,.148-.08*push+.052*draw,strike)
        height=mix(height,.49*height-.027,strike)
        st[:,1]=np.minimum(st[:,1],st[:,0]+.333-.104*strike+.048*draw)
    if f=='scythe' and k=='atk_reap':
        depth+=.039*push-.087*pull
        height-=.075*pull
    if f=='staff':lateral+=.061*op
    depth=np.clip(depth,.264,.427)
    carry=mix(col(lateral,height,depth),col(t*0.,t*0.-.117,t*0.+.319),tuck)
    # Move the shaft ahead of the knees with the roll and crouch. This
    # preserves the back curve and does not trade the tuck for a shallower bend.
    fold=quint((-chest[:,1,2]-.26)/.58)
    carry[:,1]=mix(carry[:,1],.19+.062*tuck,np.maximum(fold,tuck))
    carry[:,2]=mix(carry[:,2],.302+0*t,np.maximum(fold,tuck))
    carry[:,0]*=1-.6*fold
    angle=mix(angle,t*0.-88,fold)
    pitch=mix(pitch,t*0.+3,fold)
    mid[:]=center+mul(chest,carry)
    if f=='scythe' and k=='atk_jump_right':
        angle-=15*window(t,114,135,151,173)
    # Keep the blade turn independent of the hand line.
    roll=np.rad2deg(np.arctan2((transpose(mount(face,0))@m)[:,0,2],(transpose(mount(face,0))@m)[:,0,0]))
    if f=='scythe':
        # Change the attack side without reversing the sharpened edge.
        roll=mix(np.abs(roll),np.full(n,158.),tuck)
        if k=='atk_reap':roll+=18*pull
    m[:]=chest@mount(vector(angle,pitch),roll)
    if f=='banner' and 'roll' in k:
        # The streamer starts below the head. Move both hands behind it
        # and let the flag trail outward as the shoulders pass the floor.
        st[:]-=(.218*tuck)[:,None]
    if hit and not spinTake:
        # A shoulder lean must not lower the thrust into the ground.
        # Choose the line of attack in world space at extension, and keep
        # chest-relative clearance through the load and recovery.
        if thrust:
            pitch0=3 if f=='spear' else 5
            if 'jump' in k:pitch0=-2 if k=='atk_jump' else 2
            if 'rise' in k:pitch0=8
            target=vector(-5.+(4 if k.endswith('_left') else -3 if k.endswith('_right') else 0)+4*pull,
                          pitch0+6*pull-4*draw)
            aimWeight=window(v,-31,-6,7,32)
        elif k=='atk_reap':
            target=vector(-36+59*quint((v+26)/54),8-14*push+4*pull)
            aimWeight=window(v,-36,-9,9,34)*.84
        elif f=='staff' and e['method']=='seal':
            target=vector(-48+58*quint((v+31)/60),-19*draw+8*push+24*pull)
            aimWeight=window(v,-19,2,18,39)*(.38 if 'rise' in k else .82)
        else:
            target=m[:,:,1]
            aimWeight=t*0.
        corrected=unit(mix(m[:,:,1],target,aimWeight))
        m[:]=aim(m[:,:,1],corrected)@m
    # The drop of the point in a deep tuck is limited by the ground.
    st[:,1]=np.minimum(st[:,1],st[:,0]+.362)
    return c


def combine(a,b,u):
    return tuple((blend if j in (1,3) else mix)(v,f,u) for j,(v,f) in enumerate(zip(a,b)))
def constant(c,i,n):return tuple(np.repeat(a[i][None],n,axis=0) for a in c)
def push(w,c):
    h,q,mid,m,st,opening=c
    z=(h,q,h+mid-m[:,:,1]*st.mean(1)[:,None],m)
    return z
def solve_pose(w,c,quality,locked=0,route=""):
    h,q,mid,m,st,opening=map(np.copy,c)
    z=push(w,(h,q,mid,m,st,opening))
    t=np.arange(len(h));n=len(t);active=window(t,0,12,n-13,n-1) if locked else np.ones(n)
    # Use a single shaft frame to carry both palm normals. A free hand starts
    # its release only after the support pose has been evaluated.
    for j,s in HANDS:
        palm=mul(m,[.77,-.01,-.638*s])
        if quality:
            palm=project(mul(q[:,4],[-.36,-.38*s,.89*s]),m[:,:,1])
        wrist=wrist_rotation(unit(palm),m[:,:,1])
        if locked:
            current=q[:,j].copy()
            oriented=aim(current[:,:,2],m[:,:,1])@current
            wrist=blend(oriented,wrist,active)
        q[:,j]=wrist
    # A guide across the far shoulder can fold the rear wrist onto its
    # shoulder joint. Reserve the inner reach of the arm as well as the outer.
    st[:,1]=np.minimum(st[:,1],st[:,0]+.413)
    o=z[2]
    o[:]=h+mid-m[:,:,1]*st.mean(1)[:,None]
    protect(z,w,st,active)
    for attempt in range(4):
        saved=copy7(z)
        try:
            if quality:
                solve(z,saved,w,active,st,.0,.86,repair=bool(locked))
            else:seat(z,w,st,refine=True,polish=quality)
            pp=points(z)
            dist=np.minimum(norm(pp[:,14]-pp[:,12]),norm(pp[:,37]-pp[:,35]))
            tight=dist<.099
            if not tight.any() or attempt==3:break
        except ValueError:
            if attempt==3:raise
            tight=np.ones(n,bool)
        for dst,old in zip(z,saved):dst[:]=old
        weight=filtered(maximum_filter1d(tight.astype(float),11),3.)
        st[:,1]-=.049*weight
        st[:,1]=np.maximum(st[:,1],st[:,0]+.137)
        o[:,1]-=.059*weight
        o[:,2]+=.046*weight
    assert np.linalg.det(q).min()>.99

    h,q,o,m=z
    if np.any(opening):
        p=points(z)
        # Close along the same radial path after the shoulder has braked.
        staff=w.family=='staff'
        lift=-unit(off(q[:,37],-1,w.radius))
        delta=unit(lift+([-.43,-.67,.92] if staff else [0,-.67,0])-(0 if staff else .46)*m[:,:,1])
        reach=p[:,37]-p[:,35]+delta*(opening*(.204 if staff else .142))[:,None]
        goal=p[:,35]+unit(reach)*np.minimum(norm(reach),np.maximum(.447,norm(p[:,37]-p[:,35])-.019*opening))[:,None]
        if staff and hasattr(w,'palm') and 'whirlwind' not in route:goal=w.palm(p,goal,opening,q)
        follow_hand(z,p,37,goal,opening,staff)
    if quality:joint_continuity(z,window(t,1,7,n-8,n-2))
    return z
def ground(w,c,k):
    h,q,mid,m,st,opening=c
    n=len(h);t=np.arange(n)
    floor=skin_floor(q,fk(q,h))
    h[:,1]+=.0015-floor
    if 'jump' in k:
        a=np.clip((t-96)/76,0.,1.)
        h[:,1]+=.43*4*a*(1-a)
    if 'roll' in k:
        h[:,1]+=.115*bell(t,34,56,84)
    if k=='adv_run':
        h[:,1]+=.032*np.sin(6*np.pi*t/(n-1))**4

def fit(w,k,c,quality):
    if quality:
        # Suppress the source clip reset at cyclic run boundaries.
        h,q,mid,m,st,op=c
        if k=='adv_run' or k=='atk_dash':
            for j in [1,7,8,9,10,30,31,32,33]:
                a=q[:,j]
                speed=R.from_matrix(a[1:]@transpose(a[:-1])).magnitude()
                weight=filtered(maximum_filter1d(np.r_[speed,0],9),2.)
                a[:]=blend(a,median_smooth(a,2.1),quint((weight-.085)/.13))
    ground(w,c,k)
    z=solve_pose(w,c,quality,route=k)
    if quality:
        z=support_fit(z,k)
        if hasattr(w,'plant_turn') and w.family!='scythe' and k in ('atk_whirlwind_start','atk_whirlwind_finish'):
            z=w.plant_turn(z,k)
        if 'roll' in k and w.family in ('scythe','banner'):
            h,q,o,m=z
            a=np.linspace(-np.pi,np.pi,55)
            mats=m[:,None]@spin(0,np.rad2deg(a),0)[None]
            low=(mats[:,:,1]@w.hull.T).min(2)+o[:,1,None]
            free=window(np.arange(len(h)),12,32,121,149)
            turn=angle_path(1000*np.minimum(0.,low-.036)**2,a,free,1.75)
            m[:]=m@spin(0,np.rad2deg(turn),0)
        h,q,o,m=z
        t=np.arange(len(h));active=window(t,1,13,len(t)-14,len(t)-2)
        pivot(z,w,active*(1.-c[5]))
        if 'roll' in k and w.family in ('banner','scythe'):
            # Balance tip and heel around the grip through the inverted phase.
            # Rotate the arm assembly about its own chord before the tuck.
            free=window(t,28,43,77,94)
            lift=filtered(maximum_filter1d(np.maximum(0.,.019-w.floor(z)),7),3.1)*free
            if lift.max()>.002:
                st=grips(z,w)[:,:,1];p=points(z)
                pivot0=o+m[:,:,1]*st.mean(1)[:,None]
                low=(m[:,1]@w.hull.T).argmin(1)
                lever=o+mul(m,w.hull[low])-pivot0
                axis=np.cross(lever,[0,1,0])
                rotation=R.from_rotvec(filtered(unit(axis)*(lift/np.maximum(norm(axis),.34))[:,None],2.3)).as_matrix()
                old=copy7(z)
                m[:]=rotation@m
                o[:]=pivot0+col(0,.30*lift,0)-m[:,:,1]*st.mean(1)[:,None]
                for j,s in HANDS:q[:,j]=rotation@q[:,j]
                solve(z,old,w,free,st,0.,.52)
                joint_continuity(z,free)
                pivot(z,w,free)
                # Dip the high end when the butt is still below the floor.
                # Keep the wrist pair together as the tool pivots.
                for _ in range(2):
                    if w.floor(z).min()>0:break
                    old=copy7(z)
                    protect(z,w,st,free)
                    solve(z,old,w,free,st,.0,.35)
                    joint_continuity(z,free)
        swivel(z,w,active*(1.-c[5]))
        if hasattr(w,'finish'):z=w.finish(w,k,z,c)
        if hasattr(w,'unwind'):w.unwind(w,z,c[5])
    return adjust_floor(z)
def rawpoints(c):
    p=fk(c[1],c[0]);p=p-p[:,1:2]
    pick=list(range(0,len(p),4))
    if pick[-1]!=len(p)-1:pick.append(len(p)-1)
    return dict(keys=pick,joints=SHOW,xyz=p[pick][:,SHOW].round(5).tolist())

def endpoint(source,i,n,offset):
    v=constant(source,i,n);v[0][:]+=offset
    return v

def public(w,quality):
    shots={};refs={};raw={};ports={}
    for k,e in w.templates.items():
        c,plans,capture=author(w,e)
        n=size(c);t=np.arange(n)
        # Show the time-mapped performance before the prop solve, including
        # each source's own hand, hip and lower-body directions.
        frame=rawpoints(c)
        if quality:carry(w,k,e,c)
        if hasattr(w,'shape'):w.shape(w,k,e,c,quality)
        raw[k]=c;refs[k]=dict(tracks=plans,video=capture,rig=frame)
    for port,k in PORTS.items():
        c=raw[k]
        ports[port]=constant(c,0,1)
        ports[port][0][0,[0,2]]=0
        ports[port][5][:]=0.
    for k,e in w.templates.items():
        c=raw[k];n=size(c);t=np.arange(n)
        e['motion']=refs[k]
        e['source']='Mesh2Motion + RTMW3D' if refs[k]['video'] else 'Mesh2Motion'
        e['donors']=[a['name'] for a in refs[k]['tracks'] if 'name' in a]
        entry=e.get('entry')
        start=e['start'];end=e['end']
        a=ports[start];b=ports[end]
        h,q,mid,m,st,op=c
        delta=(h[-1]-h[0])*Z
        if k.startswith('adv_') and k not in ('adv_walk','adv_sneak','adv_run') and 'roll' not in k and 'jump' not in k:delta*=0
        if k.startswith('atk_whirlwind'):delta*=0
        if k.startswith('def') or k.startswith('wpn') or k.startswith('hit'):delta*=0
        h[:]-=h[0]*Z
        hit=e['event'].get('tick',n//2)
        width=11 if k in ('adv_run','adv_walk','adv_sneak') else 28
        if quality and k=='atk_whirlwind_loop':width=12
        if entry:
            parent=next(id for id,r in w.templates.items() if r['id']==entry[0])
            stop=entry[2]*4
            y=tuple(v[np.minimum(t,len(v)-1)] for v in raw[parent])
            length=60 if 'roll' in k else 30
            if quality and 'roll' in k:
                # Finish the actual tuck before leading with either shoulder.
                start=min(134,hit-38)
                duration=42
                if hasattr(w,'landing') and w.family=='scythe' and k=='atk_roll_backward':
                    start,duration=151,64
                uu=quint((t-start)/min(duration,hit-5-start))
                c=tuple((passage if j in (1,3) else mix)(base,target,uu) for j,(base,target) in enumerate(zip(y,c)))
            else:c=combine(c,y,1-quint((t-stop)/length))
        else:c=combine(c,endpoint(a,0,n,0),1-quint(t/min(width,hit*.66)))
        c=combine(c,endpoint(b,0,n,delta),1-quint((n-1-t)/min(width,(n-1-hit)*.66)))
        raw[k]=c
    for k,e in w.templates.items():
        c=raw[k];n=size(c)
        x=fit(w,k,c,quality)
        shots[k]=x
    # A common stance is solved once. Protect its FK endpoints exactly.
    for k,e in w.templates.items():
        x=shots[k];delta=(x[0][-1]-x[0][0])*Z
        for port,i,shift in [(e['start'],0,0),(e['end'],-1,delta)]:
            for j,(dst,base) in enumerate(zip(x,shots[PORTS[port]])):
                dst[i]=base[0]+(shift if j in (0,2) else 0)
        if e.get('entry'):
            parent=next(id for id,r in w.templates.items() if r['id']==e['entry'][0])
            id,offset,stop=e['entry'];length=stop*4+1
            if quality:
                # Carry the exact plant through the branch. Solve the lower
                # body residual without changing either weapon hand.
                hold=shots[parent]
                ticks=np.arange(size(x))
                idx=np.minimum(ticks+4*offset,size(hold)-1)
                easeOut=1-quint((ticks-length+1)/(22 if 'roll' not in k else 47))
                shift=(hold[0][idx]-x[0])*easeOut[:,None]
                x[0][:]+=shift;x[2][:]+=shift
                chestBefore=points(x)[:,4].copy()
                for j in (1,7,8,9,10,30,31,32,33):
                    x[1][:,j]=blend(x[1][:,j],hold[1][idx,j],easeOut)
                # The hip rotation also carries the spine origin.
                x[2][:]+=points(x)[:,4]-chestBefore
                if hasattr(w,'landing'):x=w.landing(w,k,x)
                x=adjust_floor(x)
                shots[k]=x
            for dst,base in zip(x,shots[parent]):dst[:length]=base[4*offset:4*offset+length]
        if k in PORTS.values():assert not raw[k][5][0]
    if quality and hasattr(w,'reroute'):
        for shot in shots.values():w.reroute(shot)
    return shots,raw

def connect(w,e,shots,raw,roles):
    n=e['frames'];t=phase(n);ix=np.arange(n)
    def glide(k):return np.where(k<=1,k,1+4*np.tanh((k-1)/4))
    if e.get('combo'):
        a,b=roles[e['attack']],roles[e['target']]
        i,j=e['depart'],e['resume']
        l=np.minimum(i+glide(ix),size(shots[a])-1)
        r=np.maximum(0,j-glide(ix[::-1]))
        shift=(shots[a][0][i]-shots[b][0][j])*Z+[0,0,.18 if 'dash' in b else .105]
    else:
        a,b=PORTS[e['start']],PORTS[e['end']]
        l=r=np.zeros(n);shift=np.zeros(3)
    e['_shift']=shift.tolist()
    def controls(route,clock,travel):
        x=move(sample7(shots[route],clock),travel)
        h,q,o,m=x
        st=grips(x,w)[:,:,1];op=interpolate(raw[route][5],clock)
        st[:,1]=mix(st[:,1],interpolate(raw[route][4],clock)[:,1],op)
        return x,(h,q,o+m[:,:,1]*st.mean(1)[:,None]-h,m,st,op)
    A,L=controls(a,l,np.zeros(3));B,Rt=controls(b,r,shift)
    u=quint((t-.021)/.941);swing=quint((t-.066)/.89)
    active=window(t,.025,.32,.73,.975)
    h,q,mid,m,st,op=combine(L,Rt,u)
    pa,pb=points(A),points(B)
    aa,bb=transpose(A[1][:,4]),transpose(B[1][:,4])
    m=q[:,4]@blend(aa@A[3],bb@B[3],swing)
    grip=mix(mul(aa,L[2]+L[0]-pa[:,4]),mul(bb,Rt[2]+Rt[0]-pb[:,4]),swing)
    grip[:,2]+=.037*active
    grip[:,1]+=.034*active
    mid=fk(q,h)[:,4]-h+mul(q[:,4],grip)
    free=window(ix,1,9,n-10,n-2)
    c=h,q,mid,m,st,op
    z=push(w,c)
    first=9 if pa[0,9,1]>pa[0,32,1] else 32
    e['swingFirst']=first
    goals=[]
    for foot in feet:
        begin,end=(.16,.41) if foot==first else (.61,.87)
        g=mix(pa[:,foot],pb[:,foot],ramp(t,begin,end))
        g[:,1]=mix(g[:,1],shoeBase(q,foot)+.002+.078*bell(t,begin-.045,(begin+end)/2,end+.045),free)
        goals.append(g)
    g1,g2=goals if first==9 else goals[::-1]
    line=(g1-g2)*Z
    fraction=dot(mix(g2,g1,.31+.38*ramp(t,.411,.56))-shift_load(z,w),line)/np.maximum(.003,dot(line,line))
    h+=limit9(fraction[:,None]*line,.093)*window(t,.025,.145,.77,.97)[:,None]
    h[:,1]-=.029*active
    stepped(z,goals,free)
    z=solve_pose(w,c,True,1,a+"__"+b)
    if hasattr(w,'unwind'):w.unwind(w,z,op)
    result=friction10(adjust_floor(z),action='transfer')
    for v,src,dst in zip(result,A,B):
        v[:2]=src[:2];v[-2:]=dst[-2:]
    return result,op

def template(w):
    meta=load(path(w.stem,'D'))
    root=meta['asset']['extras']
    public={};links={}
    fields='id route label frames duration entry start end swingFirst transition combo attack target depart resume landing'.split()
    for a in meta['animations']:
        before=a['extras']
        e={j:before[j] for j in fields if j in before}
        e['event']={j:before['event'][j] for j in ('tick','face','key','mode','at','times') if j in before['event']}
        if e['event']:
            e['method']=before['method']
        e.update(support='handle',source='connection',donors=[])
        if e['transition']:links[a['name']]=e
        else:public[e['route']]=e
    w.templates=public
    return links,{k:root[k] for k in ('transitions','combinations')}

def put(doc,w,k,e,x,op,stage):
    e['revision']=REV[stage];n=size(x)
    if e['event']:
        c=np.zeros((n,10));c[:,7]=op
        write_event(w,e,x,c)
        e['event']['at']=e['event']['tick']/120
        if stage in ('N','F') and w.family=='staff' and e['method']=='seal':
            p=points(x)
            e['event']['palmAxis']=unit(p[:,37]-p[:,36]).tolist()
        video=e['motion']['video']
        if video and stage in ('E','F'):
            mid=video['clock'][e['event']['tick']]
            e['videoCue']=[video['clip'],max(0.,mid-.55),mid,mid+.86]
    if op.max()>1e-7:e['guideOpen']=op.round(7).tolist()
    e['delta']=e.pop('_shift',((x[0][-1]-x[0][0])*Z).tolist())
    e['hips']=x[0].tolist();e['travel']=e['delta'][2]
    items={};emit(items,w.key,x[2],x[3])
    doc.take(k,np.arange(n)/120,(points(x),x[1]),items,e)

def build(stem,stage,configure=None):
    quality=stage in ('E','F')
    w,parts=setup(stem);links,contract=template(w)
    if configure:configure(w)
    parent=sha(path(stem,'N' if stage=='F' else 'M')) if quality else None
    doc=w.doc('B',parent)
    tags=doc.doc['asset']['extras']
    tags.update(**contract,stage=stage,revision=REV[stage],clockContract=sha(path(stem,'D')),performance='Independent source retarget')
    shots,raw=public(w,quality)
    print(stem,stage,'public',len(shots),flush=True)
    for k,x in shots.items():put(doc,w,w.slot(k),w.templates[k],x,raw[k][5],stage)
    if not quality:
        tags.update(transitions={p:{q:[] for q in PORTS} for p in PORTS},combinations={})
    else:
        roles={w.slot(k):k for k in shots}
        for ix,(k,e) in enumerate(links.items()):
            x,op=connect(w,e,shots,raw,roles)
            put(doc,w,k,e,x,op,stage)
            if ix%30==0:print(stem,ix,k,flush=True)
    w.save(doc,stage)

if __name__=='__main__':
    phase_name,stem=sys.argv[1:]
    if phase_name=='audit':
        from poles_e_check import verify
        verify(stem)
    else:build(stem,STAGE[phase_name])


