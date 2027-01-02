"""R10 | landing compression, stance-edge constraints and delayed greatsword response."""
from stance9_check import *
from scipy.interpolate import CubicHermiteSpline
SLOT10='sword_2h_r10'
DEST10=OUT/'B'/(SLOT10+'.glb')
PARENT10='3d41baf234007f5e84acc883d4b69cf4f335093d3428e86708a7fcbdb57b1159'
assert sha(DEST9)==PARENT10
jumps=[k for k in public if k.startswith(('atk_jump','adv_jump'))]
moves=[k for k in jumps if k.startswith('adv_')]
actors=atks+moves
z2=np.zeros((2,3))
def ramp(t,a,b):
    return quint((t-a)/(b-a))
def bell(t,a,b,c):
    return ramp(t,a,b)*(1-ramp(t,b,c))
def hermite(y,t,keys,values,rates):
    a,b=keys[0],keys[-1]
    curve=CubicHermiteSpline(keys,[y[a],*values,y[b]],[y[a]-y[a-1],*[v/HZ for v in rates],y[b+1]-y[b]])
    y[a:b+1]=curve(t[a:b+1])

def carry10(x,hips,tilt,torso,roll):
    # The hilt, hands and elbows follow a delayed thoracic rotation as one assembly.
    h,q,o,m=x
    old=points(x)[:,4]
    for j,a in [(1,tilt),(2,tilt*.7+torso*.30),(3,tilt*.32+torso*.68)]:
        q[:,j]=q[:,j]@spin(a,0,roll*(j/3))
    c=q[:,4];turn=c@spin(torso,0,roll)@transpose(c)
    q[:,4:7]=turn[:,None]@q[:,4:7]
    q[:,6]=q[:,6]@spin(-.6*torso,0,-.6*roll)
    for sl in [slice(11,30),slice(34,53)]:q[:,sl]=turn[:,None]@q[:,sl]
    h[:]=hips
    o[:]=points(x)[:,4]+mul(turn,o-old)
    m[:]=turn@m

def legs10(x,goals,active,push=None):
    # Parallel-transport the bend plane instead of changing the knee branch near extension.
    h,q,o,m=x;p=points(x)
    for i,g,s in zip(feet,goals,[1,-1]):
        j=i-2;old=q[:,j:i].copy()
        axis=unit(p[:,i]-p[:,j]);pole=p[:,j+1]-p[:,j]
        normal=unit(pole-axis*dot(pole,axis)[:,None])
        hint=p[:,j]+.21*mul(aim(axis,g-p[:,j]),normal)
        if push is not None:hint+=s*q[:,1,:,0]*push[:,None]
        solve(q,j,p[:,j],g,hint)
        q[:,j:i]=blend(old,q[:,j:i],active)
    return x

def landKey(k):
    if k=='atk_jump':return 174
    return 171 if k=='atk_jump_right' else 172

def jump10(k):
    original=motion9(k)
    h,q,o,m=x=copy7(original)
    n=len(h);t=np.arange(n);b=landKey(k)
    p=points(x)
    if k=='atk_jump_right':
        # R9 starts turning the unloaded leg before the last grounded key.
        # Move the yaw into flight, with the same airborne follow-through and cut.
        clock=t-5.4*window(t,84,96,110,137)
        remap=sample7(original,clock)
        h,q,o,m=x=move(remap,h-remap[0])
        # Retiming world rotations also shifts the interpolated palm sockets.
        ref=points(x)
        seats=[ref[:,j]+grip_offset(q[:,j],s)-st*m[:,:,1] for j,s,st in [(14,1,STATIONS[0]),(37,-1,STATIONS[1])]]
        o[:]=mix(o,.5*(seats[0]+seats[1]),window(t,80,84,135,140))
        # Share the airborne turn over the whole free arc of the foot.
        for j in [9,10,32,33]:
            track=R.from_matrix(q[:,j]).as_quat()
            track*=np.r_[1,np.cumprod(np.sign(dot(track[1:],track[:-1])) )][:,None]
            q[:,j]=blend(q[:,j],R.from_quat(smooth9(track,4.7,axis=0)).as_matrix(),window(t,96,104,121,141))
    for i in feet:
        rise=bell(t,85,96,111)
        q[:,i]=q[:,i]@spin(8.5*rise,0,0)
        q[:,i+1]=q[:,i+1]@spin(3*rise,0,0)
    hips=h.copy()
    hermite(hips[:,1],t,[74,87,96,110],[.696,.791],[1.34,2.32])
    front=k=='atk_jump'
    if front:
        # R9 floated at the bottom of its arc. Extend towards contact first,
        # then allow the pelvis to settle while the blade is still descending.
        hermite(hips[:,1],t,[143,163,b,193,211,249],[.835,.679,.515,.504],[-2.1,-1.78,0,.035])
    else:
        # Dissipate the vertical impulse in a flexed stance, keeping lateral cuts clear.
        end=b+(31 if k.endswith('left') else 44)
        bottom=b+19
        depth={'atk_jump_left':.010,'atk_jump_right':.012,'atk_jump_backward':.022}.get(k,.024)
        h0=h[b,1]+.011
        hermite(hips[:,1],t,[b-14,b,b+9,bottom,end],[h0,h[b+9,1]-.006,h[bottom,1]-depth],[-1.60,-1.18,-.13])
    hips[:,2]-=.021*bell(t,b-5,b+14,b+46)
    hips[:,2]+=.012*bell(t,76,92,109)
    tilt=2.4*bell(t,61,76,98)-1.65*bell(t,90,100,119)+4.5*bell(t,b-4,b+13,b+45)
    torso=1.1*bell(t,72,90,108)-1.7*bell(t,91,105,125)
    # Torque about the grasp depends on the horizontal lever arm of the sword.
    lever=norm(m[:,:,1]*Z)
    lag=(2.35+1.65*lever)*bell(t,b-1,b+18,b+40)-1.05*bell(t,b+22,b+38,b+55)
    if k in ('atk_jump_left','atk_jump_right'):lag*=.24
    if front:lag*=.57
    torso+=lag
    roll=-m[:,0,1]*1.9*bell(t,b-2,b+19,b+41)
    carry10(x,hips,tilt,torso,roll)
    # Reserve weapon clearance inside the solve, before placing the legs.
    height=np.maximum(.004-(W@m[:,1].T+o[:,1]).min(0),0)
    height=smooth9(maximum_filter1d(height,5),1.5)
    h[:,1]+=height;o[:,1]+=height
    now=points(x);goals=[]
    for j,i in enumerate(feet):
        if front and j:
            # Keep the rear foot on the ball through push and load transfer.
            q[:,i:i+2]=blend(q[:,i:i+2],broadcast(q[228,i:i+2],n),window(t,147,172,266,284))
        base=shoeBase(q,i)
        g=now[:,i].copy()
        grounded=window(t,65,86,96,104 if k=="atk_jump_right" else 113)
        toe=mix(p[:,i],broadcast(p[87,i],n),ramp(t,73,87))
        toe[:,1]=base+.0026
        toe[:,1]+=np.maximum(0,h[:,1]-h[96,1])*(t>96)
        g=mix(g,toe,grounded)
        land=b+(2 if j==1 and front else 0)
        settle=window(t,b-14,b+1,b+32,b+56)
        pad=p[:,i].copy()
        if front:
            # Catch the forward load with a staggered stance. Only the unqueued
            # recovery steps back, with the other shoe braced throughout.
            release,finish=(235,259) if j==0 else (263,287)
            dest=p[228,i].copy()
            dest[2]+=.059 if j==0 else 0.
            pad=mix(broadcast(dest,n),p[:,i],ramp(t,release+3,finish-3))
            settle=window(t,b-24,b-1,release+4,finish-2)
        pad[:,1]=base+.0024+np.maximum(0,land-t)*(.014 if front else .016)
        g=mix(g,pad,settle)
        if front:
            g[:,1]+=.035*window(t,release,release+8,finish-8,finish)
        goals.append(g)
    active=window(t,64,80,111,119)+window(t,b-29,b-15,b+119,b+131)
    result=legs10(x,goals,np.minimum(1,active))
    return adjust_floor(result)

def friction10(x,gain=1.,action=None):
    # Solve for the shortest continuous ankle correction that cancels horizontal
    # movement of a given sole vertex over each loaded interval. Release in flight.
    h,q,o,m=z=copy7(x)
    p,vs,y=support(x)
    n=len(h);t=np.arange(n);goals=[]
    edge=window(t,0,1,n-2,n-1)
    for j,(i,v) in enumerate(zip(feet,vs)):
        speed=slips(v)
        gap=np.maximum(y[1:,j],y[:-1,j])
        w=240*quint((.014-gap)/.002)
        if action=='transfer':
            # A fast toe-off can cross the contact band between adjacent keys.
            w[(y[1:,j]+y[:-1,j])<.024]=240
        if action in jumps:
            # The lowest shoe point reaches the contact band between keys.
            # Complete the horizontal placement one interval before impact.
            touch=landKey(action)+(2 if j and action=='atk_jump' else 0)
            w[touch-1]=240
        if action=='atk_whirlwind_finish' and j==1:
            # During the turning pivot this boot passes just above the other foot.
            w[:93]=0
        sol=correct9(speed,w,z2,z2,.000004)
        if action=='atk_roll_right' and not j:
            # Fit the first contact at the tucked knee, clear of the forearm.
            sol-=sol[132]*window(t,84,120,140,172)[:,None]
        if action=='atk_whirlwind_finish' and j:
            sol*=ramp(t,77,108)[:,None]
        goals.append(p[:,i]+gain*limit9(sol,.176))
    legs10(z,goals,edge)
    for a,b in zip(z,x):a[:2]=b[:2];a[-2:]=b[-2:]
    return z
@lru_cache(None)
def step10(k):
    x=motion9(k)
    if k=='atk_whirlwind_loop':return x
    source=jump10(k) if k in jumps else x
    if k in ('atk_dash','atk_sneak_rise'):
        # The initial planted boot was moving before the first running step.
        _,vs,_=support(x)
        t=np.arange(size(x))
        lead=-slips(vs[0])[0]
        source=move(x,lead*((t>0)*(1-ramp(t,22,46)))[:,None])
    result=friction10(source,action=k)
    if k=='atk_jump':
        # The unqueued tail starts after the two outgoing handoff keys.
        # Load the back shoe before retracting the lead foot, then reverse.
        t=np.arange(size(result))
        # Allow time for the load shift, consuming part of the relaxed tail.
        u=np.clip((t-229)/21,0,1)
        clock=t-12*(u*u*(3-2*u))*(1-ramp(t,278,333))
        assert np.all(np.diff(clock)>0)
        h,q,o,m=result=sample7(result,clock)
        p=points(result)
        a=window(t,229,249,255,280)
        b=window(t,262,278,292,330)
        hips=h+col(-.100*a+.033*b,-.010*a-.009*b,-.021*a-.016*b)
        carry10(result,hips,1.9*a+1.4*b,1.3*window(t,235,253,260,283),2.5*a-1.2*b)
        legs10(result,[p[:,i] for i in feet],window(t,229,231,327,331),.080*a)
        tail=friction10(part(result,slice(229,None)))
        result=cat(part(result,slice(None,229)),tail)
    return result

def join10(l,r,old,e):
    a,b=e['depart'],e['resume']
    start=part(step10(l),slice(a,a+2))
    end=move(part(step10(r),slice(b-1,b+1)),e['delta'])
    h,q,o,m=z=copy7(old)
    n=len(h);t=phase(n);ix=np.arange(n)
    p=points(old)
    # Carry the torso corrections into each connector. Both hand sockets and
    # the whole weapon move around the same chest axis, even at subframes.
    for k,src,dist in [(0,start,ix),(-1,end,ix[::-1])]:
        j=1 if k==0 else -2
        fade=1-ramp(dist,1,.32*(n-1))
        offset=src[0][k]-h[k]
        velocity=src[0][j]-h[j]-offset
        offset=offset+(dist*np.exp(-np.maximum(0,dist-1)/4))[:,None]*velocity
        h+=fade[:,None]*offset
        chest=points(z)[:,4].copy()
        rot=src[3][k]@m[k].T
        turn=blend(m,rot@m,fade)@transpose(m)
        q[:,1:7]=blend(q[:,1:7],(src[1][k,1:7]@transpose(q[k,1:7]))@q[:,1:7],fade)
        for arm in [slice(11,30),slice(34,53)]:q[:,arm]=turn[:,None]@q[:,arm]
        o[:]=points(z)[:,4]+mul(turn,o+offset*fade[:,None]-chest)
        m[:]=turn@m
    pa,pb=points(start)[0],points(end)[-1]
    goals=[]
    for i in feet:
        # A new placement can be reached only while this particular foot is free.
        s=ramp(t,.127,.407) if i==e['swingFirst'] else ramp(t,.587,.853)
        da,db=pa[i]-p[0,i],pb[i]-p[-1,i]
        goal=p[:,i]+mix(broadcast(da,n),broadcast(db,n),s)*Z
        goal[:,1]+=da[1]*(1-ramp(t,.01,.116))+db[1]*ramp(t,.884,.99)
        goal[:,1]=np.maximum(goal[:,1],shoeBase(q,i)+.0016)
        goals.append(goal)
    spread=.027*window(t,.31,.52,.68,.90) if (l,r)==('atk_sweep_l','atk_sneak_rise') else None
    if l==r=='atk_sweep':
        # Leave bend range in both knees at the extremes of the long lateral stride.
        drop=.019*window(t,.23,.37,.62,.78)
        h[:,1]-=drop;o[:,1]-=drop
    if l=='atk_sweep_l' and r=='atk_jump_right':
        # Ease the inside knee through the direction change while the sole stays fixed.
        i=32
        path=points(z)
        hint=smooth9(path[:,i-1]-path[:,i-2],3.,axis=0)
        before=q[:,i-2:i].copy()
        solve(q,i-2,path[:,i-2],goals[1],path[:,i-2]+hint)
        q[:,i-2:i]=blend(before,q[:,i-2:i],window(t,.21,.38,.71,.89))
    legs10(z,goals,np.ones(n),spread)
    if l=='atk_jump':
        # Let the hip finish moving over the receiving leg before unloading the other foot.
        i=e['swingFirst'];j=41-i
        body=points(z);line=(body[:,i]-body[:,j])*Z
        fraction=dot(mass9(z,body)-body[:,j],line)/np.maximum(.002,dot(line,line))
        missing=max(.565-fraction[(t>=.54)&(t<=.57)].mean(),0.)
        if missing:
            lean=limit9(missing*line,.038)*window(t,.37,.54,.605,.80)[:,None]
            h+=lean;o+=lean
            legs10(z,goals,np.ones(n))
    for v,c,d in zip(z,start,end):
        v[:2]=c;v[-2:]=d
    # Cover fractional contact at rapid exits and heel lifts.
    fast=r=='atk_dash' or (l,r) in {('atk_sweep','atk_sweep'),('atk_jump_right','atk_sweep_r'),('atk_sweep_l','atk_jump_right'),('atk_roll','atk_sneak_rise')}
    return friction10(z,action='transfer' if fast else None)

def bake10():
    d=load(DEST9)
    doc=Asset();doc.add_prop(dict(key=key,name='Kit499sword'))
    doc.doc['asset']=copy.deepcopy(d['asset'])
    doc.doc['asset']['extras'].update(motionParent=PARENT10,revision=10)
    lookup={role(k):k for k in actors}
    for a in d['animations']:
        k=a['name'];e=copy.deepcopy(a['extras'])
        x=motion9(k)
        if e.get('combo'):
            l,r=lookup[e['attack']],lookup[e['target']]
            x=join10(l,r,x,e)
            e.update(revision=10)
            if r==entries[-1]:print('Transferred',l,flush=True)
        elif k in lookup:
            name=lookup[k];x=step10(name)
            e.update(revision=10)
            if name in jumps:
                b=landKey(name)
                e['landing']=dict(push=96,touch=b,absorb=b+19)
            if 'tick' in e['event']:
                track=tip(x);j=e['event']['tick']
                e['event'].update(trajectory=track.tolist(),base=(x[2]+.225*x[3][:,:,1]).tolist(),reach=float(track[j,2]))
            print(k,metrics(x),flush=True)
        h,q,o,m=x;e['hips']=h.tolist()
        items={};emit(items,key,o,m)
        doc.take(k,np.arange(len(h))/HZ,(points(x),q),items,e)
    tmp=DEST10.with_suffix('.partial');doc.save(tmp);tmp.replace(DEST10)
    print('Exported',DEST10.name,sha(DEST10),len(doc.doc['animations']),flush=True)
if __name__=='__main__':bake10()



