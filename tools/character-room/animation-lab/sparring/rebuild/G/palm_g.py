"""Condition the palm around the rigid handle without sliding the contact point."""
from action import *
def edge_smooth(x,sigma):
    # Include fixed samples beyond the end of the stroke. Retain the exact boundary.
    y=filtered(x,sigma)
    t=np.arange(len(x));r=sigma*3.5; t=t.reshape((-1,)+(1,)*(x.ndim-1))
    return y+(x[0]-y[0])*(1-quint(t/r))+(x[-1]-y[-1])*(1-quint(t[::-1]/r))

def settle(w,z,op,amount=.64):
    candidate=copy7(z);h,q,o,m=candidate
    axis=m[:,:,1];p=points(z);t=np.arange(len(p))
    st=grips(z,w)[:,:,1]
    fade=window(t,0,8,len(t)-9,len(t)-1)
    for idx,(j,sign) in enumerate(HANDS):
        # Work in the hand's longitudinal plane. Avoid projecting a nearly axial
        # forearm onto an arbitrary normal when it briefly aligns with the tool.
        keep=1.-maximum_filter1d((op>.000001).astype(float),7) if j==37 else np.ones(len(t))
        keep*=quint(filtered(keep,2.7))
        v=project(q[:,j,:,0],axis);fore=sign*unit(p[:,j]-p[:,j-1])
        err=np.arctan2(dot(axis,np.cross(v,fore)),dot(v,fore))
        pull=amount*filtered(np.clip(err,-.84,.84),3.2)*fade
        phase=np.unwrap(np.arctan2(dot(v,m[:,:,2]),dot(v,m[:,:,0])))
        turn=phase-edge_smooth(phase,2.5)+pull
        aim0=rotate(axis,v,turn*keep)
        wrist=wrist_rotation(aim0,axis)
        start=p[:,j-2]
        end=o+st[:,idx,None]*axis-off(wrist,sign,w.radius)
        # Blend toward the measured contact azimuth at the reach limit.
        for _ in range(5):
            far=norm(end-start)>.4628
            if not far.any():break
            turn*=1-.55*maximum_filter1d(far.astype(float),5)
            wrist=wrist_rotation(rotate(axis,v,turn*keep),axis)
            end=o+st[:,idx,None]*axis-off(wrist,sign,w.radius)
        line=unit(end-start)
        old=unit(p[:,j]-start)
        d=norm(end-start);span=(.24**2-.223**2+d*d)/(2*np.maximum(.001,d))
        pole=project(p[:,j-1]-start,old)
        local=mul(transpose(q[:,4]),pole)
        pole=project(mul(aim(old,line),mix(pole,mul(q[:,4],edge_smooth(local,2.4)),keep*.86)),line)
        elbow=start+line*span[:,None]+np.sqrt(np.maximum(0,.24**2-span**2))[:,None]*pole
        mask=(keep>.00001)&(t>0)&(t<t[-1])&(d<=.463)
        for a,r in [(j-2,elbow-start),(j-1,end-elbow)]:

            vec=unit(r)*sign
            ref=q[:,4] if a==j-2 else wrist
            anchor=aim(ref[:,:,0],vec)@ref
            original=q[:,a]
            twist=np.unwrap(np.arctan2(dot(vec,np.cross(anchor[:,:,1],original[:,:,1])),dot(anchor[:,:,1],original[:,:,1])))
            angle=mix(twist,edge_smooth(twist,4.),keep)
            mat=R.from_rotvec(vec*angle[:,None]).as_matrix()@anchor
            q[mask,a]=mat[mask]
        digits(q,j,sign,wrist,axis,w.radius)
        q[~mask,j:j+16]=z[1][~mask,j:j+16]
        q[~mask,j-2:j]=z[1][~mask,j-2:j]
    return candidate

def dense(w,parts,x,op):
    h,q,o,m=x
    t,p,r,o,m,_=sample_glb(np.arange(len(h))/120,points(x),q,{key:np.column_stack([o,quat(m)])},{},True)
    errs=norm(grips((p[:,1],r,o,m),w)[:,:,[0,2]])
    errs[np.interp(np.arange(len(t))/2,np.arange(len(h)),op)>0,1]=0
    hit=contacts(parts,p,r,o,m)
    return len(set().union(*hit.values())),float(errs[1::2].max()*1000),float(errs[::2].max()*1000)
def stabilize(w,parts,z,op,start):
    base=part(z,slice(start,None));amount=op[start:]
    old=motion_cost(base)
    if old[0]<53 and old[2]<8:return
    v=settle(w,base,amount)
    new=motion_cost(v)
    if new[0]>old[0]+(2. if new[2]<old[2]*.75 else .15) or new[2]>old[2]+.3 or new[3]>old[3]*1.18+1:return
    c,g,a=dense(w,parts,v,amount)
    if c or a>.02 or g>max(1.25,dense(w,parts,base,amount)[1]+.05):return
    for dst,src in zip(base,v):dst[:]=src
def link_fix(w,parts,k,z,op):
    if w.family!='scythe' or k not in {'link_roll_'+j+'__'+a for j in ('backward','right') for a in ('rise','sneak_rise')}:return z
    best=dense(w,parts,z,op)[0];out=z
    if best==0:return z
    t=np.arange(len(op));free=window(t,1,13,t[-1]-13,t[-1]-1)
    for offset in ([.026,.014,.046],[-.039,.022,.063],[.068,-.043,.04],[0.,-.051,.09]):
        v=copy7(z)
        v[2][:]+=mul(v[1][:,4],offset)*free[:,None]
        solve(v,z,w,free,grips(z,w)[:,:,1],.12,.79,True)
        for a,b in zip(v,z):a[:2]=b[:2];a[-2:]=b[-2:]
        contacts0,g,a=dense(w,parts,v,op)
        if contacts0<best and g<2.8 and a<.01 and motion_cost(v)[2]<22:
            best=contacts0;out=v
        if not best:break
    return out
def tuck_time(w,parts,x,op):
    # Redistribute only the airborne inversion. Keep the takeoff and plant,
    # and preserve the branch at key 84. Re-solve fingers on the new grid.
    from flow7 import sample7
    a,b=37,83
    src=part(x,slice(a,b+1))
    mid=np.arange(a,b+1)
    u=(mid-64.)/10.
    phase=mid-.51*(mid-64.)*np.exp(-u*u)*window(mid,a,48,75,b)
    y=sample7(x,phase)
    v=settle(w,y,op[a:b+1],.07)
    v=adjust_floor(v)
    for d,s in zip(v,src):d[0]=s[0];d[-1]=s[-1]
    v0=copy7(x)
    for d,s in zip(v0,v):d[a:b+1]=s
    c,g,m=dense(w,parts,v0,op)
    if c or m>.01 or w.floor(v0).min()<-.0002 or g>=dense(w,parts,x,op)[1]:return
    for d,s in zip(x,v0):d[:]=s
 
def open_elbow(w,parts,z,op):
    # The open hand is nearly straight at the cut. A single pole reversal
    # can hide behind a steady palm. Parallel-transport both neighbours.
    if op[2]<.5 or motion_cost(z)[1]<25:return
    p=points(z);a=p[:,35];b=p[:,37];u=unit(b-a)
    pole=project(p[:,36]-a,u)
    coords=np.arange(size(z))
    endpoint=9
    while endpoint>3 and op[endpoint]<=.01:endpoint-=1
    # Follow the release through the first free-hand samples.
    phase=quint((coords-1)/(endpoint-1))
    b=b.copy()
    b[2:endpoint]=mix(broadcast(b[1],size(z)),broadcast(b[endpoint],size(z)),phase)[2:endpoint]
    u=unit(b-a)
    before=mul(aim(broadcast(u[1],size(z)),u),pole[1])
    after=mul(aim(broadcast(u[endpoint],size(z)),u),pole[endpoint])
    smoothPole=unit(mix(before,after,quint((coords-1)/(endpoint-1))))
    d=norm(b-a);span=(.24**2-.223**2+d*d)/(2*np.maximum(.001,d))
    elbow=a+span[:,None]*u+np.sqrt(np.maximum(0.,.24**2-span*span))[:,None]*smoothPole
    y=copy7(z);q=y[1];r=slice(2,endpoint)
    for j,vec in [(35,elbow-a),(36,b-elbow)]:
        q[r,j]=aim(q[r,j,:,0],-unit(vec[r]))@q[r,j]
    local=transpose(q[:,36])@q[:,37]
    target=q[r,36]@blend(broadcast(local[1],size(z))[r],broadcast(local[endpoint],size(z))[r],phase[r])
    shift=target@transpose(q[r,37])
    q[r,37:53]=shift[:,None]@q[r,37:53]
    if motion_cost(y)[1]<motion_cost(z)[1] and not dense(w,parts,y,op)[0]:
        z[1][:]=q

def transfer(w,parts,k,z,op):
    # Keep the first and last two samples of every connector exact.
    z=link_fix(w,parts,k,z,op)
    open_elbow(w,parts,z,op)
    old=motion_cost(z)
    if old[2]>8 or old[0]>72:
        y=part(z,slice(1,-1))
        stabilize(w,parts,y,op[1:-1],0)
    return z
if __name__=='__main__':
    for stem in FAMILIES:
        w,parts=setup(stem);links,_=template(w)
        for k in ['atk_whirlwind_start','atk_whirlwind_loop','atk_front','atk_dash','atk_roll','atk_reap','def_parry','adv_roll_backward']:
            if k not in w.templates:continue
            x,e=read_stage(w,'G',w.slot(k));op=np.array(e.get('guideOpen',np.zeros(len(x[0]))))
            y=settle(w,x,op)
            print(stem,k,np.round(motion_cost(x)[[0,2]],1),np.round(motion_cost(y)[[0,2]],1),np.round(dense(w,parts,y,op),2))
        if stem=='scythe':
            for k in ['link_roll_backward__rise','link_roll_right__rise']:
                z,e=read_stage(w,'G',k);op=np.zeros(size(z))
                z=link_fix(w,parts,k,z,op)
                print(k,dense(w,parts,z,op))




