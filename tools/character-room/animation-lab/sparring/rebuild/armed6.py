"""All public 828C greatsword actions on the same 53-bone R5 comparison rig."""
from sweep5 import *
import gzip
from functools import lru_cache

CAP=WORK/'armed6.json.gz'
assert sha(DEST5)=='b0d0f7536a5ad71ae7a14ec7b16cd8cceac7cfde5228e00ed69ae2a6db902b57'
record=json.loads(gzip.decompress(CAP.read_bytes()))
assert record['pins']==rig.BANK['pins']
bank=record['clips']
catalog=json.loads((ROOT/'Art/_incoming/motion828/828c/check-1798440722676/catalog.json').read_bytes())
assert sorted(bank)==sorted(x for x in catalog['combo'] if '_sword_2h_' in x)==sorted(x for x in catalog['actions'] if '_sword_2h_' in x)
assert len(bank)==40
def short(k):return k[4:].replace('_sword_2h','')
codes={short(k):k for k in bank}
slots={k:v for v,k in next(a for a in rig.BANK['actors'] if a['stem']==STEM)['ids'].items()}
labels={'wpn_block':'大劍・舊制格擋','wpn_idle':'大劍・舊制待機'}
SLOT6='sword_2h_r6'
RAW='sword_2h_828'
key='Kit499sword-690-690-0.0120'
L=1.496625
_,ip,iq,ii,_=get('B',SLOT5,'idle')
ref=ii[key][0]
G=matrix(ref[3:7])
palm={j:G.T@iq[0,j] for j in (14,37)}
origin=iq[0,4].T@(ref[:3]-.5*(ip[0,12]+ip[0,35]))
ready=iq[0,4].T@G
defence={'def_guard','def_block','def_parry','wpn_block'}
gaits={'adv_walk','adv_run','adv_sneak'}
vertical={'atk_jump':44,'atk_roll':47,'atk_front':35}
prefix={'atk_dash':('adv_run',0,18),'atk_rise':('adv_crouch',30,6),'atk_sneak_rise':('adv_sneak',0,6)}
for direction in ['','_left','_right','_backward']:
    prefix['atk_jump'+direction]=('adv_jump'+direction,0,18)
    prefix['atk_roll'+direction]=('adv_roll'+({'':'_forward','_left':''}.get(direction,direction)),0,21)

def read(name):
    src=bank[codes[name]]
    p,r,it=rig.unpack(src)
    q=r@rig.BIND[:,:3,:3].transpose(0,2,1)
    item=next(iter(it.values()))
    return p,q,item[:,:3],matrix(item[:,3:7])

def transpose(m):return m.swapaxes(-1,-2)
def broadcast(x,n):return np.broadcast_to(x,(n,)+x.shape).copy()
def interpolate(t,v):return CubicSpline(np.arange(len(v)),v)(t)
def rotation(t,q):
    a=q.reshape(len(q),-1,3,3)
    return np.stack([Slerp(np.arange(len(q)),R.from_matrix(m))(t).as_matrix() for m in a.swapaxes(0,1)],1).reshape((len(t),)+q.shape[1:])
def axisroll(m,alpha):
    return m@spin(0,np.rad2deg(alpha),0)
def lift(a,y):
    flat=a.copy();flat[:,1]=0
    return unit(flat)*np.sqrt(np.maximum(0,1-y*y))[:,None]+col(0,y,0)
def cut_index(name,t,tip,hips):
    d=tip-hips
    if name in vertical:at=vertical[name]
    elif 'whirlwind' in name:at={'atk_whirlwind_finish':22,'atk_whirlwind_start':46}.get(name,t[-1]*.55)
    elif 'roll' in name:at=55
    elif 'jump' in name:at=39
    elif name=='atk_dash':at=32
    else:at=35
    band=np.abs(t-at)<(15 if 'whirlwind' in name else 8)
    return int(np.argmax(np.where(band,d[:,2]-.8*abs(d[:,0])-.3*abs(tip[:,1]-1.),-20)))

def position(name,t,q,p,x,a):
    n=len(t);c=q[:,4]
    # Keep the captured arc in chest space. Open low carries to clear the knees.
    grip=x+col(.008,.022,.096)
    grip[:,0]=np.clip(grip[:,0],-.115,.115)
    grip[:,1]=np.clip(grip[:,1],-.223,.238)
    grip[:,2]=np.clip(grip[:,2],.293,.398)
    stance=np.clip((-a[:,0]-.68)*3.25,0,1)
    arc=unit(a+col(0,0,.33*stance))
    if name.startswith('adv_') and 'roll' not in name and name not in gaits:
        arc=broadcast(ready[:,1],n)
        grip=origin+(x-x[0])*.55
    if name in gaits or name=='atk_dash':
        w=np.ones(n) if name in gaits else 1-quint((t-18)/7)
        grip=mix(grip,col(-.026,-.16,.335)+(x-x[0])*.42,w)
    if name in ('atk_front','atk_sweep','atk_sweep_l','atk_whirlwind','atk_whirlwind_start','atk_rise','atk_sneak_rise','atk_jump','atk_jump_left','atk_jump_right','atk_jump_backward'):
        a0=20 if 'jump' in name else 7
        low=1-quint((t-a0)/8)
        grip=mix(grip,origin,low)
        arc=unit(mix(arc,ready[:,1],low))
    if name=='atk_dash':
        correction=window(t,35,40,52,60)
        grip=mix(grip,col(.015,-.084,.371),correction)
        arc=unit(mix(arc,ready[:,1],.78*correction))
    if name in vertical:
        at=vertical[name]
        prep={'atk_front':6,'atk_jump':21,'atk_roll':30}[name]
        u=window(t,prep,prep+10,at-2,at+5)
        # Bring the crossguard ahead of the brow before turning the edge down.
        grip[:,2]=np.maximum(grip[:,2],.352*u)
        grip[:,1]=mix(grip[:,1],.092+.055*arc[:,1],u)
        arc=unit(mix(arc,unit(col(-.14,.96,.18)),.48*u))
    if 'whirlwind' in name:
        grip[:,0]*=.52
        grip[:,2]=np.maximum(.354,grip[:,2])
    if name in ('adv_roll_backward','atk_roll_backward','atk_sweep_l','atk_rise','atk_sneak_rise'):
        clear=quint((t-(t[-1]-19))/9)
        if name=='adv_roll_backward':clear=quint((t-40)/10)
        if 'roll_backward' in name:clear+=1-quint(t/7)
        arc=unit(mix(arc,ready[:,1],clear))
        grip=mix(grip,origin,clear)
    if name=='atk_roll_right':
        grip[:,1]+=.186*window(t,29,34,38,45)
        grip[:,2]+=.055*smooth_peak(t,31,38,45)
    if name=='atk_sneak_rise':
        lift_in=1-quint((t-10)/14)
        arc=unit(mix(arc,ready[:,1],lift_in))
        grip=mix(grip,origin,lift_in)
    if name in defence:
        # The open left palm supports the flat beyond the crossguard.
        theta=np.deg2rad(32+(.0*t if name=='wpn_block' else 3*np.sin(np.pi*t/t[-1])**2))
        push=peak(t,4,15,31) if name!='def_guard' else np.sin(np.pi*t/t[-1])**2
        if name=='def_parry':theta+=.23*push
        arc=col(np.cos(theta),np.sin(theta),0)
        grip=col(-.258+(.043*push if name=='def_parry' else 0*t),-.246+.025*push,.30+(.065 if name=='def_parry' else -.038 if name!='def_guard' else .008)*push)
    if name in ('atk_sweep','atk_sweep_l'):
        grip[:,2]+=.06*window(t,5,9,16,22)
    return grip,mul(c,arc)

def frame(name,t,q,p,o,axis,contact):
    c=q[:,4];n=len(t)
    # Transport a neutral sword frame without a singularity at a vertical blade.
    z=mul(c,ready[:,1])
    m=aim(z,axis)@c@ready
    if name in defence:
        normal=c[:,:,2]
        return np.stack((normal,axis,np.cross(normal,axis)),axis=-1)
    if name.startswith('atk_'):
        tip=o+L*axis
        j=cut_index(name,t,tip,p[:,1])
        v=np.gradient(tip,t,axis=0)
        def measure(i):
            local=mul(transpose(m[i]),v[i])
            return np.arctan2(local[:,0],local[:,2])
        if 'whirlwind' in name:
            # A repeating turn uses a continuous edge, shared across all three segments.
            tangent=np.cross([0,1,0],axis)
            loc=mul(transpose(m),tangent)
            phase=np.arctan2(loc[:,0],loc[:,2])
            angle=np.unwrap(2*phase)/2
            angle-=np.pi*round(np.median(angle)/np.pi)
            weight=np.ones(n)
            if name in ('atk_whirlwind','atk_whirlwind_start'):weight*=quint((t-15)/15)
            if name in ('atk_whirlwind','atk_whirlwind_finish'):weight*=quint((t[-1]-t-15)/12)
            angle=angle*weight
        else:
            i=np.flatnonzero(abs(t-t[j])<=2.5)
            phase=np.unwrap(2*measure(i))/2
            phase-=np.pi*round(phase[len(phase)//2]/np.pi)
            angle=np.interp(t,t[i],phase)*window(t,t[j]-12,t[j]-2,t[j]+2,t[j]+14)
        m=axisroll(m,angle)
        if name.endswith(('wind_start','wind_finish')) and 1<t[j]<t[-1]-1:
            d=mul(transpose(m),v)
            phase=np.arctan2(d[j,0],d[j,2])
            phase-=np.pi*round(phase/np.pi)
            m=axisroll(m,phase*smooth_peak(t,max(t[j]-7,0),t[j],min(t[-1],t[j]+7)))
    return m

def solve_arm(q,p,j,s,goal,wrist,weapon,o,clearance=False):
    c=q[:,4];base=p[:,j-2];d=unit(goal-base)
    # Select one continuous elbow path around the forearm axis. Penalise the pommel,
    # excessive wrist deviation and a pole that crosses the inside of the torso.
    side=c[:,:,0]*s
    guide=.75*side-.59*c[:,:,1]-.06*c[:,:,2]
    u=unit(guide-dot(guide,d)[:,None]*d)
    v=np.cross(d,u)
    l=norm(goal-base)
    along=(.24**2-.223**2+l*l)/(2*l)
    center=base+along[:,None]*d
    radius=np.sqrt(np.maximum(.0,.24**2-along**2))
    angles=np.deg2rad(np.arange(-90,91,5))
    dirn=u[:,None]*np.cos(angles)[None,:,None]+v[:,None]*np.sin(angles)[None,:,None]
    bend=center[:,None]+radius[:,None,None]*dirn
    fore=unit(goal[:,None]-bend)
    cost=1-dot(fore,wrist[:,None,:,0]*s)+.27*angles**2
    cost+=4*np.maximum(0,dot(dirn,c[:,None,:,1])+.05)**2
    cost+=5*np.maximum(0,-dot(dirn,side[:,None]))**2
    for a in [.24,.46,.68,.9]:
        y=goal[:,None]*(1-a)+bend*a
        h=mul(transpose(weapon)[:,None],y-o[:,None])
        dist=np.sqrt(h[:,:,0]**2+h[:,:,2]**2+np.maximum(0,abs(h[:,:,1]+.02)-.14)**2)
        cost+=(15000 if clearance else 2600)*np.maximum(0,.068-dist)**2
        guard=np.sqrt(h[:,:,0]**2+(h[:,:,1]-.145)**2+np.maximum(0,abs(h[:,:,2])-.132)**2)
        cost+=(15000 if clearance else 3100)*np.maximum(0,.076-guard)**2
    if clearance:
        # Screen the distal upper arm against the chest and the forearm against both knees.
        elbow=mul(transpose(c)[:,None],bend-p[:,None,4])
        shoulder=mul(transpose(c),base-p[:,4])
        for weight in [.48,.7,1.]:
            z=elbow*weight+shoulder[:,None]*(1-weight)
            dist=np.hypot(z[:,:,0]/.237,z[:,:,2]/.193)
            cost+=48*np.maximum(0,1.045-dist)**2
        for foot in (8,31):
            for part in (.58,.83,1.):
                knee=(p[:,foot]*part+p[:,foot-1]*(1-part))[:,None]
                along=np.clip(dot(knee-bend,fore),0,.223)
                dist=norm(knee-bend-fore*along[:,:,None])
                cost+=4000*np.maximum(0,.126-dist)**2
    # Solve over time, so a small cost change cannot switch the elbow branch.
    score=cost[0];path=[]
    penalty=9*(angles[:,None]-angles)**2
    for row in cost[1:]:
        trials=score[:,None]+penalty
        path.append(trials.argmin(0));score=row+trials.min(0)
    ix=[score.argmin()]
    for a in path[::-1]:ix.append(a[ix[-1]])
    ang=lowpass(angles[ix[::-1]],2.3)
    pole=np.cos(ang)[:,None]*u+np.sin(ang)[:,None]*v
    elbow=center+radius[:,None]*pole
    upper=unit(elbow-base);lower=unit(goal-elbow)
    y=s*unit(np.cross(lower,upper))
    q[:,j-2]=basis(s*upper,y)
    q[:,j-1]=aim(wrist[:,:,0]*s,lower)@wrist

def hold(q,p,m,o,support,frames=None):
    for j,s,st in [(14,1,STATIONS[0]),(37,-1,STATIONS[1])]:
        wrist=frames.get(j,m@palm[j]) if frames else m@palm[j]
        delta=st*m[:,:,1]-grip_offset(wrist,s)
        if support and s==1:
            wrist=np.stack([m[:,:,1],-m[:,:,0],m[:,:,2]],axis=2)@spin(0,-43,0)
            # Palm faces the rear flat. Fingers extend along the spine.
            delta=.399*m[:,:,1]-.0585*m[:,:,0]
        yield j,s,wrist,delta

def pose(name,t,q,hip,local,a):
    n=len(t);c=q[:,4]
    defence_pose=name in defence
    for j,s in [(11,1),(34,-1)]:
        q[:,j]=c@spin(0,-s*(19+6*a[:,1]),s*(-3+9*a[:,1]))
    p=fk(q,hip);center=.5*(p[:,12]+p[:,35])
    grip,axis=position(name,t,q,p,local,a)
    o=center+mul(c,grip)
    base=axis.copy()
    for _ in range(6):
        y=(.026-o[:,1])/L
        alpha=np.maximum(base[:,1],y)
        if name in gaits:alpha=(.004-o[:,1])/L
        if name=='atk_dash':alpha=mix(alpha,(.004-o[:,1])/L,1-quint((t-18)/5))
        axis=lift(base,alpha)
        m=frame(name,t,q,p,o,axis,None)
        arms=list(hold(q,p,m,o,defence_pose))
        for _ in range(5):
            for j,s,wrist,delta in arms:
                v=o+delta-p[:,j-2]
                o-=unit(v)*np.maximum(0,norm(v)-.448)[:,None]
    return hip,q,o,m

def fit(name,t,q,hip,m,o,defence_pose):
    p=fk(q,hip);axis=m[:,:,1]
    frames={}
    for j,s,wrist,delta in hold(q,p,m,o,defence_pose):
        if defence_pose and s==1:continue
        solve_arm(q,p,j,s,o+delta,wrist,m,o)
        v=mul(transpose(m),q[:,j-1,:,0]*s)
        # Permit a controlled grip change for the trailing blade and overhead load.
        a=palm[j][:,0]*s
        lateral=np.arctan2(v[:,0]*a[2]-v[:,2]*a[0],v[:,0]*a[0]+v[:,2]*a[2])
        if s==1:lateral=np.where(lateral<-2.50,lateral+2*np.pi,lateral)
        flex=section(v,a)
        roll=lowpass(np.clip(lateral,-1.42,2.34)*quint((flex-35)/63),6.)
        # Move around the free side of the pommel when raising the trailing grip.
        if s==1 and name=='adv_sneak':roll=np.full_like(roll,-2.2)
        if s==1 and name=='atk_sneak_rise':roll=mix(roll,-2.2,1-quint((t-7)/9))
        if defence_pose:roll=roll*.0-.82
        frames[j]=axisroll(m,roll)@palm[j]
        if s==-1:
            # Let the sword turn in the front palm before the crossguard sweeps past the forearm.
            spans={'atk_dash':(1.,18,22,25,30),'atk_jump_backward':(-.70,48,54,61,67),
                   'atk_jump_left':(-.70,49,54,61,67),'atk_jump_right':(-.38,49,54,61,67),
                   'atk_rise':(-.70,6,11,21,28)}
            if name in spans:
                strength,*limits=spans[name]
                frames[j]=axisroll(m,roll+strength*window(t,*limits))@palm[j]
    arms=list(hold(q,p,m,o,defence_pose,frames))
    for _ in range(8):
        for j,s,wrist,delta in arms:
            v=o+delta-p[:,j-2]
            o-=unit(v)*np.maximum(0,norm(v)-.453)[:,None]
    for j,s,wrist,delta in arms:
        solve_arm(q,p,j,s,o+delta,wrist,m,o,True)
        if defence_pose and s==1:
            q[:,j]=wrist
            for f in range(5):
                for k in range(3):
                    q[:,j+1+3*f+k]=wrist@spin(0,(-12 if f==0 else (f-2.5)*2),0)
        else:wrapped_fingers(q,j,s,wrist,axis)
    return hip,q,o,m

def skin_floor(q,p):
    low=np.full(len(q),2.)
    for j in range(1,53):
        v=BODY['POSITION'][BODY['JOINTS_0'][:,0]==j]-POS[j]
        if len(v):low=np.minimum(low,p[:,j,1]+(q[:,j,1]@v.T).min(1))
    return low

def join_section(dst,src,weight,idx,delta):
    h,q,o,m=dst
    sh,sq,so,sm=src
    h[:]=mix(h,sh[idx]+delta,weight)
    q[:]=blend(q,sq[idx],weight)
    o[:]=mix(o,so[idx]+delta,weight)
    m[:]=blend(m,sm[idx],weight)

def edges(name,t,x):
    h,q,o,m=x
    k=np.zeros(len(t),dtype=int)
    shift=h[-1]-h[0];shift[1]=0
    if name in prefix:
        move,offset,end=prefix[name]
        _,sh,sq,so,sm=motion6(move)
        ix=np.minimum(len(sh)-1,np.round((t+offset)*4).astype(int))
        join_section(x,(sh,sq,so,sm),1-quint((t-end)/(11 if name=='atk_sneak_rise' else 5)),ix,h[0]-sh[ix[0]])
    if name=='atk_whirlwind_start' or name=='atk_whirlwind_finish':
        _,sh,sq,so,sm=motion6('atk_whirlwind_loop')
        start=name.endswith('start')
        ix=np.clip(np.round((t-(t[-1] if start else 0))*4).astype(int)+(len(sh)-1 if start else 0),0,len(sh)-1)
        delta=h[-1 if start else 0]-sh[ix[-1 if start else 0]]
        join_section(x,(sh,sq,so,sm),1-quint(((t[-1]-t) if start else t)/5),ix,delta)
    if name in gaits|{'adv_watch','adv_crouch','wpn_idle','atk_whirlwind_loop'}:
        join_section(x,x,quint((t-t[-1]+3)/3),k,np.zeros(3))
    if name in defence:
        if name!='def_guard':
            _,sh,sq,so,sm=motion6('def_guard')
            join_section(x,(sh,sq,so,sm),1-window(t,0,7,t[-1]-7,t[-1]),k,np.zeros(3))
        else:join_section(x,x,quint((t-t[-1]+4)/4),k,np.zeros(3))

@lru_cache(None)
def motion6(name):
    if name in ('atk_sweep_r','adv_idle'):
        t,p,q,it,_=get('B',SLOT5,'attack' if name=='atk_sweep_r' else 'idle')
        i=it[key]
        if name=='adv_idle':
            t=np.linspace(0,3,361)
            p,q,i=[broadcast(v[0],len(t)) for v in (p,q,i)]
        return t*30,p[:,1],q,i[:,:3],matrix(i[:,3:7])
    p,r,o,w=read(name)
    t=np.arange((len(p)-1)*4+1)*.25
    c=transpose(r[:,4])
    local=interpolate(t,mul(c,o-.5*(p[:,12]+p[:,35])))
    a=unit(interpolate(t,mul(c,w[:,:,1])))
    q=rotation(t,r)
    h=interpolate(t,p[:,1]-[0,0,p[0,1,2]])
    # Preserve airborne height and root travel. Translate the entire rig for floor correction.
    y=floor(q,fk(q,h))
    h[:,1]+=np.maximum(.002-y,-.018)
    if name in ('atk_whirlwind','atk_whirlwind_start','atk_roll_right'):
        # The transferring boot passes around the planted shoe on the larger rig.
        b=fk(q,h)
        if name=='atk_roll_right':
            j=30
            shift=mul(q[:,1],col(-.245,.085,.005))*window(t,37,40.7,43.5,47)[:,None]
        else:
            j=7
            phase=window(t,33,38,45,50)
            if name=='atk_whirlwind':phase+=window(t,55,61,69,74)+window(t,78,86,96,101)+window(t,106,110,122,127)
            shift=mul(q[:,1],col(.104,.022,-.035))*phase[:,None]
        solve(q,j,b[:,j],b[:,j+2]+shift,b[:,j+1]+.5*shift)
    x=pose(name,t,q,h,local,a)
    edges(name,t,x)
    fit(name,t,q,h,x[3],x[2],name in defence)
    if 'roll' in name or 'jump' in name or name in defence or name in ('adv_run','atk_dash') or 'whirlwind' in name:
        low=skin_floor(q,fk(q,h))
        dy=np.maximum(0,.002-low)
        from scipy.ndimage import maximum_filter1d
        dy=np.maximum(dy,lowpass(maximum_filter1d(dy,7),2))
        h[:,1]+=dy;x[2][:,1]+=dy
    # Carry exact source samples through the branch, including the elbow swivel.
    if name in prefix:
        move,offset,end=prefix[name]
        src=motion6(move)
        length=end*4+1
        shift=h[0]-src[1][offset*4]
        for i,y in enumerate(x):
            y[:length]=src[1+i][offset*4:offset*4+length]+(shift if i in [0,2] else 0)
    if name in gaits|{'adv_watch','adv_crouch','wpn_idle','atk_whirlwind_loop','def_guard'}:
        for y in x:y[-1]=y[0]
    if name in ('atk_whirlwind_start','atk_whirlwind_finish') or name in defence-{'def_guard'}:
        chain=name.startswith('atk_')
        src=motion6('atk_whirlwind_loop' if chain else 'def_guard')
        indices=([-1] if name.endswith('start') else [0]) if chain else [0,-1]
        for end in indices:
            delta=h[end]-src[1][0] if chain else np.zeros(3)
            for i,v in enumerate(x):v[end]=src[i+1][0]+(delta if i in (0,2) else 0.)
    return (t,*x)

def original(name):
    p,q,o,w=read(name)
    dz=np.array([0,0,p[0,1,2]])
    return np.arange(len(p)),p[:,1]-dz,q,o-dz,w

def take(doc,name,candidate):
    action=codes[name]
    t,h,q,o,m=(motion6 if candidate else original)(name)
    p=fk(q,h);items={};emit(items,key,o,m)
    tip=o+L*m[:,:,1]
    e={}
    role=slots.get(action,action)
    if name.startswith('atk_'):
        j=cut_index(name,t,tip,h)
        if name=='atk_sweep_r':j=int(round(35*(len(t)-1)/64))
        e=dict(mode='melee',key=key,tick=j,at=float(t[j]/30),times=(t/30).tolist(),reach=float(tip[j,2]),
               trajectory=tip.tolist(),base=(o+.225*m[:,:,1]).tolist())
    info=dict(id=action,label=labels.get(name,bank[action]['label']),frames=len(t),duration=float(t[-1]/30),
              revision=6 if candidate else 0,source='828C',donors=[action],event=e,hips=h.tolist(),travel=float(h[-1,2]),
              support='flat' if name in defence else 'handle',floorMin=float(floor(q,p).min()),route=name)
    if name in prefix:
        a,b,d=prefix[name];info['entry']=[codes[a],b,d]
    doc.take(role,t/30,(p,q),items,info)
    return info

def bake(candidate):
    doc=Asset();doc.add_prop(dict(key=key,name='Kit499sword'))
    dest=OUT/'B'/((SLOT6 if candidate else RAW)+'.glb')
    meta=doc.doc['asset']['extras']=dict(stem=STEM,bank='B',props=[key],control=sha(OUT/'B'/'sword_2h.glb'),revision=6 if candidate else 0,
         basis='m +Y up +Z facing',projectCapture=sha(CAP),pins=record['pins'],motionParent=sha(DEST5) if candidate else sha(CAP))
    for name in codes:
        info=take(doc,name,candidate)
        print('R6' if candidate else '828C',name,info['frames'],flush=True)
    assert len(doc.doc['animations'])==40
    tmp=dest.with_suffix('.partial')
    doc.save(tmp);tmp.replace(dest)
    print(dest,sha(dest),flush=True)

if __name__=='__main__':
    bake(False);bake(True)

