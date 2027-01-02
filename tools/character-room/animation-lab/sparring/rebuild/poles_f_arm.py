from poles_e import *
def unwind(w,z,op):
    """Ease the forearm bend around the shoulder-to-palm line without sliding the fingers."""
    h,q,o,m=z;n=len(h);p=points(z);t=np.arange(n)
    fade=window(t,1,11,n-12,n-2)
    angles=np.deg2rad(np.arange(-64,65,4))
    for j,s in HANDS:
        base=p[:,j-2];end=p[:,j];line=unit(end-base)
        goal=q[:,j,:,0]*s
        free=fade*(1.-op if j==37 else 1)
        if (section(unit(end-p[:,j-1]),goal)*free).max()<46:continue
        turn=arc(line,broadcast(angles,n))
        elbow=base[:,None]+mul(turn,(p[:,j-1]-base)[:,None])
        fore=unit(end[:,None]-elbow)
        cost=12*(.74-dot(fore,goal[:,None])).clip(0)**2
        cost+=2.8*(.03+dot(unit(elbow-base[:,None]),q[:,None,4,:,1])).clip(0)**2
        for f,r in ((.16,.059),(.38,.068),(.7,.076),(1.,.08),(1.4,.086),(1.7,.09)):
            pt=elbow*f+end[:,None]*(1-f) if f<=1 else elbow*(2-f)+base[:,None]*(f-1)
            d=mul(transpose(m)[:,None],pt-o[:,None])
            d[:,:,1]-=d[:,:,1].clip(*w.ends)
            cost+=32000*(r-norm(d)).clip(0)**2
            if f>.4:
                cost+=1300*(.16-norm(pt-p[:,None,6])).clip(0)**2
                local=mul(transpose(q[:,4])[:,None],pt-p[:,None,4])
                cost+=20*(1-np.hypot(local[:,:,0]/.215,local[:,:,2]/.175)).clip(0)**2
        # Prefer the original elbow when there is no wrist benefit.
        cost+=.73*angles**2
        correction=angle_path(cost,angles,free,2.5)
        q[:,j-2:j]=R.from_rotvec(line*correction[:,None]).as_matrix()[:,None]@q[:,j-2:j]

def plant_turn(z,k):
    """Cross the distance between low and spinning stances in two weighted steps."""
    h,q,o,m=z;t=phase(len(h));p=points(z)
    from_spin=k.endswith('finish')
    first=32 if from_spin else 9
    goals=[]
    balance=unit((p[:,41-first]-p[:,first])*Z)
    # Transfer the load before liftoff. The other shoe follows the first plant.
    lean=.061*window(t,.025,.15,.36,.54)-.062*window(t,.44,.61,.83,.98)
    h+=balance*lean[:,None];o+=balance*lean[:,None]
    for j in feet:
        start,end=(.15,.40) if j==first else (.61,.86)
        weight=quint((t-start)/(end-start))
        for a in [j,j+1]:
            q[:,a]=blend(np.repeat(q[:1,a],len(h),0),np.repeat(q[-1:,a],len(h),0),weight)
        goal=mix(p[:1,j],p[-1:,j],weight)
        goal[:,1]=shoeBase(q,j)+.002+.081*bell(t,start,(start+end)/2,end)
        goals.append(goal)
    stepped(z,goals,window(t,0,.08,.92,1))
    return z


def reroute(z):
    """Compare equivalent elbow paths in a frame parallel transported along the arm."""
    h,q,o,m=z;p=points(z);t=np.arange(len(h))
    for j,s in HANDS:
        base=p[:,j-2];end=p[:,j];axis=unit(end-base)
        elbow=p[:,j-1]
        bend=project(elbow-base,axis)
        parallel=mul(aim(axis[:-1],axis[1:]),bend[:-1])
        twist=np.arctan2(dot(axis[1:],np.cross(parallel,bend[1:])),dot(parallel,bend[1:]))
        phi=np.r_[0.,np.cumsum(twist)]
        total=phi[np.minimum(t+10,t[-1])]-phi[np.maximum(t-10,0)]
        active=(abs(total)>3.95)&(t>13)&(t<t[-1]-13)
        for begin,stop in ranges9(active):
            i=begin+np.argmax(abs(total[begin:stop]))
            a,b=i-12,i+12
            # Remove a redundant revolution while keeping both end poses.
            step=np.sign(total[i])*2*np.pi
            turn=quint((t-a)/(b-a))
            direct=(1-turn)*phi[a]+turn*(phi[b]-step)
            delta=(direct-phi)*window(t,a-1,a+7,i,i+1)+(direct+step-phi)*window(t,i,i+1,b-7,b+1)
            delta=R.from_rotvec(axis*delta[:,None]).as_matrix()
            alt=base+mul(delta,elbow-base)
            # Reconstruct upper and lower twist in the chest and hand frames.
            # Applying the elbow delta to the whole forearm twists the wrist.
            for k,vec,ref in [(j-2,unit(alt-base)*s,q[:,4]),(j-1,unit(end-alt)*s,q[:,j])]:
                align=aim(ref[:,:,0],vec)@ref
                old=q[:,k]
                twist=np.arctan2(dot(vec,np.cross(align[:,:,1],old[:,:,1])),dot(align[:,:,1],old[:,:,1]))
                angle=twist[a]+turn*np.angle(np.exp(1j*(twist[b]-twist[a])))
                weight=window(t,a,a+6,b-6,b)
                angle=twist+weight*np.angle(np.exp(1j*(angle-twist)))
                frame=R.from_rotvec(vec*angle[:,None]).as_matrix()@align
                old[a+1:b]=frame[a+1:b]

