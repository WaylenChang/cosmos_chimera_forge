"""Preserve the action clock while clearing the loaded phase and locking the supporting shoe."""
from action import *

def polish(w,k,c,e):
    h,q,mid,m,st,op=c
    n=len(h);t=np.arange(n);v=t-e['event'].get('tick',0);f=w.family
    long=f in ('spear','banner')
    if 'whirlwind' in k and long:
        # Widen the line on withdrawal. Do not draw the tail through the chest.
        hits=e.get('beats',[])
        snap=sum((bell(t,b-24,b,b+24) for b in hits),t*0.)
        front=unit(mix(mul(q[:,4],[-.85,.08,.51]),vector(t*0.-2,t*0.+4),snap))
        m[:]=aim(m[:,:,1],front)@m
        pivot=fk(q,h)[:,4]-h
        mid[:]=pivot+mul(q[:,4],col(.048-.02*snap,-.073+.033*snap,.332+.064*snap))
        st[:,1]=st[:,0]+.292-.127*snap
    if 'roll' in k:
        # Keep the head behind the shaft in the inverted frame.
        high=window(t,35,48,73,84)
        if f=='banner':
            mid[:]+=mul(q[:,4],[0,-.091,.013])*high[:,None]
            mid[:,1]-=.077*bell(t,42,60,79)
        mid[:,1]+=.005*bell(t,88,104,120)
        if k.endswith('right'):
            mid[:]+=mul(q[:,4],[.064,-.048,.102])*bell(t,124,145,166)[:,None]
        if k=='adv_roll_right':mid[:,1]+=.03*bell(t,103,114,127)
    if f=='staff' and k=='atk_jump':
        weight=window(v,-18,-5,10,24)
        target=mul(q[:,4],[-.68,.18,.71])
        m[:]=aim(m[:,:,1],unit(mix(m[:,:,1],target,weight*.62)))@m
    if f=='scythe':
        if k=='atk_reap':
            # Turn the shoulders under the hook as the edge is delivered.
            active=window(v,-40,-20,12,31)
            yaw=-69+27*bell(v,-19,4,29)
            target=mul(q[:,4],vector(yaw,19-26*bell(v,-21,1,26)))
            m[:]=aim(m[:,:,1],unit(mix(m[:,:,1],target,active*.93)))@m
            mid[:]+=mul(q[:,4],[.065,-.052,.057])*active[:,None]
        elif k=='atk_sweep_l':
            weight=window(v,-54,-36,-14,6)
            target=mul(q[:,4],[-.88,.13,.45])
            m[:]=aim(m[:,:,1],unit(mix(m[:,:,1],target,.92*weight)))@m
            mid[:]+=mul(q[:,4],[.036,0,.043])*weight[:,None]
        elif 'whirlwind' in k:
            target=mul(q[:,4],[-.975,.14,.18])
            m[:]=aim(m[:,:,1],unit(mix(m[:,:,1],target,.14+0.*t)))@m

def free_floor(w,z,k):
    if 'roll' not in k:return
    h,q,o,m=z
    # While the body is airborne, lift only enough to keep the tail above the ground.
    t=np.arange(len(h))
    d=maximum_filter1d((.009-w.floor(z)).clip(0),9)
    lift=filtered(d,1.7)*window(t,28,39,81,98)
    h[:,1]+=lift;o[:,1]+=lift
def lock(z,k,start):
    h,q,o,m=z;n=len(h);t=np.arange(n)
    if 'roll' not in k:return
    def metric(z):
        p,vs,y=support(z)
        return sum(np.sum(norm(slips(v))*(np.maximum(y[1:,i],y[:-1,i])<.012)) for i,v in enumerate(vs))
    # A single constant planted position cannot match a rolled entry and a
    # wider fighting guard. Step into the return instead of sliding into it.
    if n>267:
        x=copy7(z);p,vs,y=support(x)
        goals=[]
        for i,j in enumerate(feet):
            a,b=(n-65,n-37) if i==1 else (n-33,n-6)
            weight=quint((t-a)/(b-a))
            for l in (j,j+1):
                x[1][:,l]=blend(np.repeat(q[n-68:n-67,l],n,0),np.repeat(q[-1:,l],n,0),weight)
            g=mix(p[n-68:n-67,j],p[-1:,j],weight)
            g[:,1]=shoeBase(x[1],j)+.002+.074*bell(t,a,(a+b)/2,b)
            goals.append(g)
        active=window(t,n-75,n-68,n-6,n-2)
        for j in (9,10,32,33):x[1][:,j]=blend(q[:,j],x[1][:,j],active)
        lean=unit((p[:,9]-p[:,32])*Z)*(.052*window(t,n-76,n-66,n-44,n-35)-.052*window(t,n-42,n-34,n-11,n-3))[:,None]
        x[0][:]+=lean;x[2][:]+=lean
        stepped(x,goals,active)
        if metric(x)<metric(z):
            for dst,v in zip(z,x):dst[:]=v
    for iteration in range(3):
        p,vs,y=support(z)
        goals=[]
        for i,j in enumerate(feet):
            gap=np.minimum(y[1:,i],y[:-1,i])
            speed=slips(vs[i]);mask=(gap<.014)
            dx=correct9(speed,mask*220.,z2,z2,.00003)
            goals.append(p[:,j]+limit9(dx,.081))
        a=window(t,start,start+9,n-11,n-2)
        x=copy7(z)
        legs10(x,goals,a)
        if metric(x)>=metric(z):break
        for dst,v in zip(z,x):dst[:]=v

def clear_tuck(w,z,k):
    if 'roll' not in k:return
    # One rotation about both shoulders transports the prop and both arms.
    # Evaluate the whole head, shin and both ends of each shoe at each key.
    h,q,o,m=z
    idx=slice(32,137);t=np.arange(len(h))[idx]
    p=points(z)[idx];q=q[idx];o=o[idx];m=m[idx]
    base=p[:,12];axis=unit(p[:,35]-base)
    angles=np.deg2rad(np.arange(-62,63,2))
    rot=arc(axis,broadcast(angles,len(t)))
    tools=rot@m[:,None];orig=base[:,None]+mul(rot,(o-base)[:,None])
    y=(tools[:,:,1]@w.hull.T).min(2)+orig[:,:,1]
    cost=5200*(.012-y).clip(0)**2
    for j,rad,offset in [(6,.165,[0,.033,.007]),(6,.14,[0,.087,0]),(4,.167,[0,0,0]),(1,.185,[0,0,0]),(2,.171,[0,0,0]),(3,.16,[0,0,0]),
        (9,.125,[0,-.026,.032]),(10,.106,[0,0,.066]),(32,.125,[0,-.026,.032]),(33,.106,[0,0,.066]),
        (8,.104,[0,-.135,0]),(31,.104,[0,-.135,0]),(8,.103,[0,-.27,0]),(31,.103,[0,-.27,0])]:
        d=p[:,None,j]+mul(q[:,None,j],offset)-orig
        a=tools[:,:,:,1]
        r=norm(d-a*dot(d,a).clip(*w.ends)[:,:,None])
        cost+=14000*(rad-r).clip(0)**2
    amount=window(t,33,46,77,85) if w.family=='banner' else t*0.
    amount+=window(t,87,97,119,131)
    if w.family=='banner':
        local=mul(transpose(q[:,None,4]),orig+tools[:,:,:,1]*.20-p[:,None,4])
        cost+=window(t,34,47,71,84)[:,None]*13000*(.224-local[:,:,2]).clip(0)**2
        for j in (8,31):
            for z0 in np.linspace(.18,.99,6):
                d=mix(p[:,j],p[:,j+1],np.full(len(t),z0))[:,None]-orig
                a=tools[:,:,:,1]
                r=norm(d-a*dot(d,a).clip(*w.ends)[:,:,None])
                cost+=14000*(.151-r).clip(0)**2
    correction=angle_path(cost,angles,amount,1.15)
    turn=R.from_rotvec(axis*correction[:,None]).as_matrix()
    for j in (12,35):q[:,j:j+18]=turn[:,None]@q[:,j:j+18]
    o[:]=base+mul(turn,o-base);m[:]=turn@m

