from flow7_check import *
from functools import lru_cache
@lru_cache(None)
def raw(k):
    t,p,q,o,m,e=read7(k,False)
    return p[:,1],q,o,m
@lru_cache(None)
def event8(k):return get('B',SLOT7,role(k))[4]['event'].get('tick')
atks=[k for k in public if k.startswith('atk_')]
exits=[k for k in atks if route(k)[1]!='spin']
entries=[k for k in atks if route(k)[0]!='spin']
def leave(k):
    if k=='atk_whirlwind':return 524
    if k.startswith('atk_jump'):return {'atk_jump':228,'atk_jump_left':192,'atk_jump_right':214,'atk_jump_backward':201}[k]
    return event8(k)+{'atk_whirlwind_finish':10,'atk_front':13,'atk_jump':13,'atk_dash':21,'atk_roll':14,'atk_sweep_r':19}.get(k,21)
def enter(k):
    if 'roll' in k:return 9
    if 'jump' in k:return 69
    if 'wind' in k:return 103
    if 'rise' in k:return 94
    return {'atk_front':95,'atk_sweep':93,'atk_sweep_r':101,'atk_sweep_l':95,'atk_dash':108}[k]

from armed6_check import W
import time
@lru_cache(None)
def actor(k):
    x=raw(k)
    return points(x)
def arc_amount(u):
    return 16*(u*(1-u))**2

def carry_pose(x,c):
    # Transport shoulders, forearms, the two grasp frames and blade as one system.
    h,q,o,m=copy7(x)
    r=c@transpose(q[:,4])
    p=fk(q,h)
    q[:,4:7]=r[:,None]@q[:,4:7]
    q[:,11:30]=r[:,None]@q[:,11:30]
    q[:,34:53]=r[:,None]@q[:,34:53]
    o=p[:,4]+mul(r,o-p[:,4])
    return h,q,o,r@m

def swing_leg(x,A,B,t,first,option):
    # Solve the stance from the loaded sole upward. The ankle is not the ground plane.
    from armed6_check import limbs
    h,q,o,m=x;p=fk(q,h)
    pa,pb=points(A),points(B)
    goals={};drop=0
    for j in [7,30]:
        i=j+2
        u=quint((t-(.012 if first==j else .496))/.49)
        lock=window(t,.009,.16,.84,.991)
        # Hold the designated contact pose while the other foot travels.
        qa=A[1][:,i:i+2];qb=B[1][:,i:i+2]
        q[:,i:i+2]=blend(blend(qa,qb,u),blend(broadcast(qa[2],len(t)),broadcast(qb[-3],len(t)),u),lock)
        ankle=q[:,i];toe=q[:,i+1]
        toeOffset=mul(ankle,POS[i+1]-POS[i])
        bottom=np.minimum((ankle[:,1]@limbs[i][0].T).min(1),toeOffset[:,1]+(toe[:,1]@limbs[i+1][0].T).min(1))
        travel=norm((pb[:,i]-pa[:,i])*Z)
        heel=np.clip(.165*travel,.023,.073)*arc_amount(u)
        ground=mix(pa[:,i],pb[:,i],u)
        pinned=mix(broadcast(pa[2,i],len(t)),broadcast(pb[-3,i],len(t)),u)
        pinned[:,1]=.0018-bottom
        ground=mix(ground,pinned,lock)+col(0,heel,0)
        if option&2:
            side=q[:,1,:,0]*(1 if j==7 else -1)
            ground+=side*(.107*arc_amount(u))[:,None]*Z
        goals[j]=ground
        reach=norm(POS[j+1]-POS[j])+norm(POS[j+2]-POS[j+1])-.009
        y=np.sqrt(np.maximum(.001,reach**2-norm((ground-p[:,j])*Z)**2))
        drop=np.maximum(drop,p[:,j,1]-ground[:,1]-y)
    amount=lowpass(maximum_filter1d(drop,4),1.7)*window(t,.009,.17,.83,.991)
    amount=np.minimum(amount,np.minimum(.132,np.maximum(0,(W@m[:,1].T+o[:,1]).min(0)-.006)))
    h[:,1]-=amount;o[:,1]-=amount;p=fk(q,h)
    for j,ground in goals.items():
        old=q[:,j:j+2].copy()
        pole=p[:,j+1]
        if option&2:
            side=q[:,1,:,0]*(1 if j==7 else -1)
            pole=pole+side*(.078*arc_amount(t))[:,None]
        solve(q,j,p[:,j],ground,pole)
        q[:,j:j+2]=blend(old,q[:,j:j+2],window(t,.009,.12,.88,.991))

def duration8(a,b):
    # A resisted lift takes longer than redirecting an already elevated swing.
    d=norm(a[3][:,1]-b[3][:,1])
    turn=R.from_matrix(b[1][4]@a[1][4].T).magnitude()
    lift=b[3][1,1]-a[3][1,1]
    theta=2*np.arcsin(np.clip(d/2,0,1))
    acceleration=(brake-.50*gravityMoment*np.clip(lift,-1,1))/inertia
    return round(HZ*np.clip(max(.38+.065*turn,math.sqrt(3.8*theta/acceleration)),.39,.76))

def run8(l,r,option=0):
    i,j=leave(l),enter(r)
    x=raw(l);y=raw(r)
    a,b=part(x,i),part(y,j)
    n=duration8(a,b)+1
    pa,pb=actor(l),actor(r)
    first=7 if pa[i,9,1]>=pa[i,32,1] else 30
    if option&1:first=37-first
    # Keep stepping forward across the cut. The receiving foot is weighted first.
    root=a[0]*Z
    step=.096 if 'roll' in r else (.22 if r=='atk_dash' else .13)
    shift=root-b[0]*Z+np.array([.034*(1 if first==7 else -1),0,step])
    t=phase(n);k=np.arange(n)
    # Sample either side of the cut with the original derivative before redirecting.
    def glide(k):
        return np.where(k<=1,k,1+6*np.tanh((k-1)/6))
    A=sample7(x,i+glide(k))
    B=move(sample7(y,j-glide(k[::-1])),shift)
    u=(k-1)/(n-3)
    drive=quint(u/.92)
    waist=quint((u-.012)/.944)
    trunk=quint((u-.036)/.945)
    weapon=quint((u-.066)/.934)
    shape=arc_amount(np.clip(u,0,1))
    # Rebound through the planted leg. Start loading the hips before the upper body.
    side=np.sign(a[3][0,1]) or 1
    c=blend(A[1][:,4],B[1][:,4],trunk)@spin(0,side*8*shape,-3*side*shape)
    h=mix(A[0],B[0],drive)
    h+=col((-.029 if first==7 else .029)*shape,-.036*shape,.031*shape)
    AA=carry_pose(A,c);BB=carry_pose(B,c)
    AA=move(AA,h-AA[0]);BB=move(BB,h-BB[0])
    # Keep the edge outside the torso. Redirect a low cut around the flank.
    def bend(src):
        hh,qq,oo,mm=src
        return (hh,qq,oo+mul(c,col(.022*side*shape,.039*shape,.025*shape)),
                c@spin((-14-(19 if option&8 else 0))*shape,side*11*shape,0)@transpose(c)@mm)
    h,q,o,m=combine(bend(AA),bend(BB),waist,weapon)
    result=(h,q,o,m)
    before=fk(q,h)[:,4]
    q[:,1]=blend(A[1][:,1],B[1][:,1],drive)@spin(0,side*7*shape,-2.5*shape*side)
    # A change to the pelvis alters the shoulder centre. Carry the tool with it.
    delta=fk(q,h)[:,4]-before
    o+=delta
    swing_leg(result,A,B,t,first,option)
    if option&4:
        for j,s in [(14,1),(37,-1)]:
            p=fk(q,h);old=q[:,j-2:j].copy()
            solve_arm(q,p,j,s,p[:,j],q[:,j],m,o,True)
            delta=q[:,j-2,:,0]*s
            base=p[:,j-2];axis=unit(p[:,j]-base)
            bend=unit(delta-axis*dot(delta,axis)[:,None])
            original=old[:,0,:,0]*s
            orig=unit(original-axis*dot(original,axis)[:,None])
            roll=np.arctan2(dot(axis,np.cross(orig,bend)),dot(orig,bend))*window(t,.008,.18,.82,.992)
            rot=R.from_rotvec(axis*roll[:,None]).as_matrix()
            q[:,j-2:j]=rot[:,None]@old
    result=adjust_floor(result)
    for v,a,b in zip(result,A,B):
        v[:2]=a[:2];v[-2:]=b[-2:]
    return result,shift

def scan8(x):
    h,q,o,m=x;p=points(x);v=norm(np.diff(tip(x),axis=0))*HZ
    gap=max(max(norm(p[:,j]+grip_offset(q[:,j],s)-o-st*m[:,:,1])) for j,s,st in [(14,1,STATIONS[0]),(37,-1,STATIONS[1])])
    wrist=max(max(section(unit(p[:,j]-p[:,j-1]),s*q[:,j,:,0])) for j,s in [(14,1),(37,-1)])
    angle=np.degrees(R.from_matrix((q[1:]@transpose(q[:-1])).reshape(-1,3,3)).magnitude()).reshape(-1,53)
    return np.round([min(v),max(v),np.max(np.abs(np.diff(v))),gap*1000,wrist,(W@m[:,1].T+o[:,1]).min()*1000,angle.max(),np.unravel_index(np.argmax(angle),angle.shape)[1]],3).tolist()

# Switch the lead foot, open a knee, swivel an elbow or increase lift on screened crossings.
routing={
 'dash>sweep_r':3,'front>sweep':4,'front>sweep_l':4,'jump>dash':1,'jump>sneak_rise':7,
 'jump_backward>rise':8,'jump_left>sweep_r':1,'jump_right>front':4,'jump_right>rise':8,
 'jump_right>roll_backward':4,'jump_right>sweep':4,'roll_left>sweep_r':1,
 'roll_right>front':4,'roll_right>sweep':4,'sweep>sweep_r':3,'sweep_l>sweep_r':3,
 'sweep_r>rise':8,'sweep_r>sweep_r':1,'whirlwind_finish>sweep_l':3,'whirlwind_finish>sweep_r':1}

def rephase(x):
    # Speed along the arc, angular momentum and acceleration of the hands jointly
    # set the clock. Keep the two end intervals at the source cadence.
    tau,grav=effort(x)
    along=dot(unit(tau),grav)
    available=np.sqrt(np.maximum(1,brake**2-dot(grav,grav)+along**2))+along
    power=np.sqrt(norm(tau)/available)
    v=norm(np.diff(tip(x),axis=0))*HZ
    k=np.arange(len(v));edge=quint(np.minimum(k,k[::-1])/8)
    target=np.maximum.reduce([v/9.8,np.minimum(power*.73,1.78),np.full(len(k),.94)])
    rate=1+edge*(lowpass(target,3)-1)
    rate+=edge*((round(rate.sum())-rate.sum())/edge.sum())
    clock=np.r_[0.,np.cumsum(rate)]
    count=round(clock[-1])
    u=PchipInterpolator(clock,np.arange(len(x[0])))(np.arange(count+1))
    u[:2]=[0,1];u[-2:]=[len(k)-1,len(k)]
    return sample7(x,u)

SLOT8='sword_2h_r8'
DEST8=OUT/'B'/(SLOT8+'.glb')
PARENT8='97106c5c449e03c9ef4c7b81100e2ff267426c6461b012591a56710765957aca'
assert sha(DEST7)==PARENT8
def link8(l,r):return 'link_'+l[4:]+'__'+r[4:]
def screened(l,r):
    # The supporting foot changes knee clearance. Reject a lead order that
    # crosses legs or clips the forearm and try the opposite support / elbow.
    option=routing.get(l[4:]+'>'+r[4:],0)
    for k in dict.fromkeys((option,option^1,option^2,option^3,option^4,*range(16))):
        rawlink,shift=run8(l,r,k);x=rephase(rawlink)
        def reader(name,mid):
            h,q,o,m=x
            t=np.arange(len(h))/HZ
            return sample_glb(t,points(x),q,{key:np.column_stack([o,R.from_matrix(m).as_quat()])},{'id':name,'event':{}},True)
        if self_contact('test',True,reader):continue
        if k!=option:
            check=audit('test',True,reader)
            if check['contacts'] or max(check['wristDeg'])>=90 or check['floorMm']<0 or max(check['gripMm'])>1.5:continue
        return x,shift,k
    raise ValueError('No support found for '+l+' / '+r)

def build8():
    doc=Asset();doc.add_prop(dict(key=key,name='Kit499sword'))
    d,b,off=filedata('B',SLOT7)
    doc.doc=copy.deepcopy(d);doc.bin=bytearray(b[off:]);doc.cache.clear()
    root=doc.doc['asset']['extras']
    paths={};root.update(revision=8,motionParent=PARENT8,combinations=paths,rate=HZ)
    labels={a['name']:a['extras']['label'].replace('大劍','').lstrip('・') for a in doc.doc['animations']}
    for l in exits:
        prev=role(l);paths[prev]={}
        for r in entries:
            nxt=role(r);id=link8(l,r)
            x,shift,variant=screened(l,r)
            h,q,o,m=x;t=np.arange(len(h))/HZ
            items={};emit(items,key,o,m)
            paths[prev][nxt]=id
            meta=dict(id=id,route=id,label=labels[prev]+' → '+labels[nxt],transition=True,combo=True,
                variant=variant,attack=prev,target=nxt,depart=leave(l),resume=enter(r),frames=len(h),duration=float(t[-1]),
                delta=shift.tolist(),travel=float(shift[2]),hips=h.tolist(),event={},support='handle',revision=8)
            doc.take(id,t,(points(x),q),items,meta)
        print(l,len(doc.doc['animations']),flush=True)
    tmp=DEST8.with_suffix('.partial');doc.save(tmp);tmp.replace(DEST8)
    print('Exported',DEST8.name,sha(DEST8),flush=True)
if __name__=='__main__':build8()

