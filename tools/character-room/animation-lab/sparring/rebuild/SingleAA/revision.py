"""AA revises the actual Z mannequin on its original clock."""
from base_aa import *
from actions import BLADES,SHIELDS,PHASES,RUSH,STANCES,rotate,limb,finish
from motion import peak,aim
from stroke import pivot
from copy import deepcopy
from functools import lru_cache
@lru_cache(None)
def grips(d):return np.load(AA/('grasp%d.npy'%d))
def digits_w(q,j,d,f):
    table=grips(d)
    u=f.clip(0,1)*(len(table)-1);i=np.minimum(u.astype(int),len(table)-2)
    q[:,j+1:j+16]=q[:,j,None]@matrix(mix(table[i],table[i+1],u-i))
def mount(q,h,it,c):
    p=fk(q,h)
    for k,v in it.items():
        d=side(k);j=14 if d==1 else 37
        if dagger(k):
            f=np.asarray(c['turns'][k],float)
            digits_w(q,j,d,f)
            rel=pivot(d,f)
        else:rel=matrix(v[:,3:7])
        v[:,:3]=p[:,j]+mul(q[:,j],seat(d,k))
        v[:,3:7]=quat(q[:,j]@rel)
def vertical(slot,q,h,it,c):
    # Put the longitudinal axis on the horizontal world X axis. The two
    # blade paths then run in the upright YZ plane, tangent to travel.
    loop=slot.endswith('loop');start=slot.endswith('start')
    u=np.arange(len(h),dtype=float)-(132 if start else 0)
    w=np.ones(len(h)) if loop else smoothstep((u+64)/34) if start else 1-smoothstep((u-3)/33)
    theta=u*np.pi/32
    # Pull in the knees at the quarter turns and open through each pass.
    phase=theta+.245*np.sin(2*theta)
    frame=spin(np.degrees(phase),0,0)@np.array([[0.,1.,0.],[0.,0.,1.],[1.,0.,0.]])
    transform=frame@transpose(q[:,4])
    gate=blend(np.broadcast_to(np.eye(3),transform.shape),transform,w)
    rotate(q,1,N,gate)
    body=q[:,4]
    for j,d in [(14,1),(37,-1)]:
        # Steer from the shoulder, keeping the hand, arm and long edge
        # together. Alternate long reach and recovery on opposite passes.
        p=fk(q,h)
        tip=p[:,j]+mul(q[:,j],[d*.052,-.041,length(next(iter(it)))])
        v=unit(tip-p[:,j-2])
        goal=mul(frame,np.c_[d*np.ones(len(h)),-.115+.04*d*np.cos(theta),-.18*d+.075*np.sin(theta)])
        if start:
            # Carry the shoulder opening from the launch into the first
            # pass. Close the lateral reach before the repeating wheel.
            goal=unit(goal+.36*peak(u,-67,-49,-28)[:,None]*frame[:,:,1])
        keep=np.broadcast_to(np.eye(3),frame.shape)
        arm=w if start or loop else 1-smoothstep((u-3)/21)
        turn=blend(keep,aim(v,goal),arm)
        rotate(q,j-2,j+16,turn)
        # Open the elbow with the pass. Both shoulders remain on the
        # straight axis even as the effective radius changes.
        p=fk(q,h)
        root=p[:,j-2];r=p[:,j]-root
        target=root+unit(r)*np.minimum(.459,norm(r)+.036)[:,None]
        old=q[:,j-2:j].copy()
        swivel(q,p,j-2,target)
        q[:,j-2:j]=blend(old,q[:,j-2:j],arm)
        a=7 if d==1 else 30
        tuck=w*(12+11*d*np.sin(theta))
        rotate(q,a,a+4,body@spin(-tuck,d*4*w,0)@transpose(body))
    temp=deepcopy(it)
    mount(q,h,temp,c)
    center=barycenter(fk(q,h),temp)
    path=np.c_[0*u,2.15+.101*np.cos(theta),(.96 if start else 0)+.90*u/64]
    h+=w[:,None]*(path-center)
    if not (start or loop):
        # Retain forward carriage through the landing, including both feet.
        h[:,2]+=.34*smoothstep((u-10)/31)
def spin_shield(s,q,h,it):
    # Shift the pivot a few centimetres toward the loaded support. Keep the
    # main hand's swing radius while drawing the shield nearer the ribs.
    t=np.arange(len(q));slot='atk_charged_spin'
    a=get('B',name(s,'Z'),slot)[4]['event']['tick'];x=t-a
    k=next(k for k in it if 'shield' in k)
    frame=q[:,4]
    load=peak(x,-117,-28,48)+.85*peak(x,0,49,112)
    weight=load*(.88 if s=='axe_1h' else 1.)
    before=fk(q,h)
    shield=before[:,14]+mul(q[:,14],seat(1,k))
    tool=before[:,37]+mul(q[:,37],seat(-1,next(iter(it))))
    inertia=2.9*(shield-h)+(1.66 if s=='axe_1h' else 1.13)*(tool-h)
    # Oppose the speed-dependent offset with a leg-supported countershift.
    shift=-.031*inertia*weight[:,None]*[1,0,1]
    shift[:,1]=-.014*weight
    support_shift(q,h,shift)
    if s=='axe_1h':
        # The axe trails the pivot. Let the loaded shoulder catch up
        # through the striking beat without increasing wrist rotation.
        snap=.95*(peak(x,-8,11,40)-peak(x,-40,-8,11))
        rotate(q,35,N,spin(0,snap,0))
    limb(q,14,-6*weight,-11*weight,9*weight)
    p=fk(q,h)
    pos=p[:,14]-.065*weight[:,None]*frame[:,:,2]
    swivel(q,p,12,pos)
def load_z(s,slot):
    t,p,q,it,c=deepcopy(get('B',name(s,'Z'),slot))
    for k,v in it.items():
        j=14 if side(k)==1 else 37
        v[:,3:7]=quat(transpose(q[:,j])@matrix(v[:,3:7]))
    return t,p[:,1].copy(),q,it,c
def bake_action(s,slot):
    if slot in PHASES:
        from impact import rush
        t,h,q,it,c=rush(s,slot)
    else:
        t,h,q,it,c=load_z(s,slot)
        if slot.startswith('atk_flurry'):
            c['label']=c['label'].replace('舞空輪斬','舞空迴旋斬')
            if slot=='atk_flurry':
                _,a,l,_,_=bake_action(s,'atk_flurry_start')
                _,b,r,_,_=bake_action(s,'atk_flurry_finish')
                h=np.vstack((a[:-1],b+a[-1]-b[0]));q=np.vstack((l[:-1],r))
            else:vertical(slot,q,h,it,c)
        if s in SHIELDS and slot=='atk_charged_spin':spin_shield(s,q,h,it)
        mount(q,h,it,c)
    t,h,q,it,c=finish(t,q,h,it,c,slot)
    c.update(note=c['id']+' · Z → AA',selected='AA')
    return t,h,q,it,c
