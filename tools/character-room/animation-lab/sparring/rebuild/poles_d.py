"""D motion layer. Metres, 120 Hz, on the sealed C branch."""
from poles_c import *
from collections import defaultdict
DR=WORKP/'D'
FAMILIES=('spear_2h','banner_2h','staff_2h','scythe')
# Each row is an independently animated control, including two unrelated
# actions meeting in a connector. Distances are relative to the C palm.
BODY,TURN,PITCH,SWING,TAIL,REAR,GUIDE,OPEN,FEED,TWIST=range(10)
def score_motion(w,e):
    n=e['frames'];t=np.arange(n);c=np.zeros((n,10))
    if not e['event']:return c
    k=e['route'][4:];hit=e['event']['tick'];u=t-hit
    start=max(1,4*e.get('entry',[0,0,0])[2]+1);end=n-2
    if k.startswith('roll'):start=max(start,min(143,hit-42))
    rampIn=min(29,max(7,(hit-start)*.75));rampOut=min(30,max(7,(end-hit)*.78))
    active=window(t,start,start+rampIn,end-rampOut,end)
    side=-1 if k.endswith('_l') or k.endswith('_left') else 1
    sweep=k.startswith('sweep');roll=k.startswith('roll');jump=k.startswith('jump')
    spinAttack=k.startswith('whirlwind')
    wind=bell(u,-54,-23,0);snap=bell(u,-21,1,24);after=bell(u,1,20,51)
    if w.family in ('spear','banner'):
        flag=w.family=='banner'
        # Bring the butt under the rear palm before entry, hold it through
        # the pass and let the guide hand travel under the rising shaft.
        c[:,TAIL]=window(u,-84,-23,16,75)
        if spinAttack and k=='whirlwind':
            c[:,TAIL]=np.maximum(c[:,TAIL],window(t,38,87,hit,end))
        if spinAttack and k in ('whirlwind_start','whirlwind_loop'):
            c[:,TAIL]=np.maximum(c[:,TAIL],window(t,1,29,n-28,n-2))
        c[:,BODY]=(-1.5*wind+(3.2 if flag else 4.8)*snap+1.5*after)
        c[:,TURN]=side*((-3*wind+4*after) if not sweep else (-6*wind+6*after))
        c[:,PITCH]=(1.4*wind-1.5*after)-c[:,BODY]*.81
        c[:,SWING]=side*(2.6*after-1.7*wind)
        c[:,REAR]=(-.086*wind-.046*after+.022*snap)*(1.15 if flag else 1)
        c[:,GUIDE]=(.172*wind+.112*after+.018*snap)*(.88 if flag else 1)
        c[:,FEED]=(.072 if flag else .089)
        release=k in (('front','dash') if flag else ('front','dash','jump','roll','sweep'))
        if release:
            c[:,OPEN]=window(u,-13,-2,4,18) if flag else window(u,-17,-3,7,22)
        # Delay the high feed until the left shoulder clears the roll.
        # A fast floor-limited feed otherwise snaps through the guide in five keys.
        if flag and k=='roll_left':
            c[:,TAIL]*=quint((u+20)/28)
        if sweep and k.endswith(('_l','_r')):
            c[:,PITCH]+=(-4.5 if flag else -2.2)*snap
    elif w.family=='staff':
        # Rooted step, winding torso, quick staff check, then an open palm seal.
        seal=k in ('dash','rise','sneak_rise','jump','sweep','whirlwind_finish','whirlwind')
        arc=bell(u,-38,-13,0);catch=bell(u,0,13,36)
        c[:,BODY]=3.3*snap-1.9*wind
        c[:,TURN]=side*(-8*arc+9.5*catch)
        c[:,PITCH]=-5*arc+3.5*catch-c[:,BODY]*.67
        c[:,SWING]=side*(-5*arc+7*catch)
        c[:,TWIST]=side*(8*wind-11*after)
        c[:,REAR]=-.046*arc+.028*snap-.038*catch
        c[:,GUIDE]=.068*arc+.045*catch
        if seal:
            # Lift the staff on the rising step, drive down through the sweep.
            c[:,PITCH]+=(-11 if 'rise' in k else 6.5 if k=='sweep' else -4.5)*snap
            c[:,TURN]+=side*(-5*wind+5*after)
            c[:,OPEN]=window(u,-22,-5,10,31)
    else:
        # The crook gets past the target before the shoulders and wrists
        # draw the cutting edge back across the body.
        reap=k=='reap'
        draw=bell(u,-4,16,43);hook=bell(u,-32,-6,13)
        c[:,BODY]=-1.9*wind+3.6*hook-2.4*draw
        c[:,TURN]=side*(-6*hook+(13 if reap else 7)*draw)
        c[:,PITCH]=-3.5*hook+4.5*draw-c[:,BODY]*.46
        c[:,SWING]=side*(-4*hook+(9 if reap else 5)*draw)
        c[:,TWIST]=side*((-18 if reap else -9)*hook+(27 if reap else 13)*draw)
        c[:,REAR]=.032*hook-(.08 if reap else .04)*draw
        c[:,GUIDE]=.062*hook+.036*draw
        c[:,FEED]=(.052*hook-.145*draw) if reap else (.032*hook-.038*draw)
    return c*active[:,None]

def link_motion(e,scores):
    n=e['frames'];z=np.zeros((n,10))
    if not e.get('combo'):return z
    i,j=e['depart'],e['resume']
    for side,keys in ((z,scores[e['attack']][i:i+2]),(z[::-1],scores[e['target']][j-1:j+1][::-1])):
        t=np.arange(n)
        rest=1-quint((t-1)/min(32,n*.56))
        future=(t-1)*np.exp(-np.maximum(0,t-2)/6)
        side+=rest[:,None]*(keys[1]+future[:,None]*(keys[1]-keys[0]))
    z[:,[OPEN,TAIL]]=np.clip(z[:,[OPEN,TAIL]],0,1)
    return z

def lean(x,transform,indices,pivot):
    h,q,o,m=x
    q[:,indices]=transform[:,None]@q[:,indices]
    o[:]=pivot+mul(transform,o-pivot)
    m[:]=transform@m

def turn_body(x,c):
    h,q,o,m=x;p=points(x)
    spine=spin(c[:,BODY],c[:,TURN],0)
    upper=[2,3,4,5,6,*range(11,30),*range(34,53)]
    lean(x,spine,upper,p[:,2])
    # Counterturn the gaze. Do not rotate the legs or the planted shoes.
    q[:,6]=spin(-.53*c[:,BODY],-.58*c[:,TURN],0)@q[:,6]
    p=points(x)
    shoulders=[4,5,6,*range(11,30),*range(34,53)]
    lean(x,spin(c[:,PITCH],c[:,SWING],0),shoulders,p[:,4])
    q[:,6]=spin(-c[:,PITCH],-c[:,SWING],0)@q[:,6]

def bounded(base,goal,offset):
    # Intersect the proposed displacement with the arm's reachable sphere.
    v=goal-base;d2=dot(offset,offset);b=dot(v,offset)
    margin=np.maximum(0,.454**2-dot(v,v))
    ratio=(-b+np.sqrt(b*b+d2*margin))/np.maximum(1.e-12,d2)
    return goal+offset*ratio.clip(0,1)[:,None]

def follow_hand(x,p,j,goal,openHand,seal=False):
    h,q,o,m=x;s=1 if j==14 else -1
    base=p[:,j-2];old=p[:,j]
    v=goal-base;u=unit(v);d=norm(v)
    span=(.24**2-.223**2+d*d)/(2*np.maximum(.001,d))
    oldLine=unit(old-base)
    pole=project(p[:,j-1]-base,oldLine)
    pole=mul(aim(oldLine,u),pole)
    elbow=base+span[:,None]*u+np.sqrt(np.maximum(0,.24**2-span**2))[:,None]*pole
    for k,vector in [(j-2,elbow-base),(j-1,goal-elbow)]:
        q[:,k]=aim(q[:,k,:,0]*s,unit(vector))@q[:,k]
    if np.any(openHand):
        wrist=q[:,j].copy()
        lower=unit(goal-elbow)
        # Extend each digit from its own knuckle, then reclose in reverse order.
        palm=aim(wrist[:,:,0]*s,lower)@wrist
        fresh=blend(wrist,palm,openHand*.73)
        if seal:
            # Bring the fingers up from the forearm axis in the last part of
            # the palm strike. The forearm still leads back into the catch.
            extended=unit(lower+np.array([0,.79,0]))
            fresh=blend(fresh,aim(fresh[:,:,0]*s,extended)@fresh,ease((openHand-.21)/.79))
        q[:,j]=fresh
        for f in range(5):
            for a in range(3):
                k=j+1+3*f+a
                angle=28 if not f else (2.45-f)*5.2
                plane=fresh@spin(0,angle,-s*(4+5*a))
                q[:,k]=blend(q[:,k],plane,ease(openHand*1.20))

def transform(w,base,c):
    x=copy7(base)
    if not np.any(c):return x
    h,q,o,m=x
    turn_body(x,c);p=points(x);axis=m[:,:,1]
    g=grips(x,w)[:,:,1];wide=w.family in ('spear','banner')
    # Widen the guide hand first, then drive from the rear. Keep each
    # station in metres in the physical prop frame throughout the movement.
    tail=(g[:,0]-w.ends[0]-c[:,FEED])*c[:,TAIL] if wide else c[:,FEED].copy()
    rear=bounded(p[:,12],p[:,14],c[:,REAR,None]*axis)
    back=dot(rear-p[:,14],axis)
    # Never close two fists onto the same station.
    maxDrive=(g[:,1]-g[:,0]-.117).clip(0)
    back=np.minimum(back,maxDrive)
    rear=p[:,14]+back[:,None]*axis
    guide=bounded(p[:,35],p[:,37],c[:,GUIDE,None]*axis)
    opening=c[:,OPEN]
    if np.any(opening):
        # Lift away along the radial direction before unfolding the front hand.
        lift=-unit(off(q[:,37],-1,w.radius))
        if w.family=='staff':
            lift=unit(lift+.78*q[:,4,:,2]-.56*q[:,4,:,0]-np.array([0,.45,0]))
        else:
            lift=unit(lift-np.array([0,.72,0])-.50*axis)
        step=.205 if w.family=='staff' else .144
        # A guide can fold its elbow and glide around the reach sphere.
        # Clipping along the lift ray could leave it on the shaft at full reach.
        v=guide+step*opening[:,None]*lift-p[:,35]
        length=norm(v)
        limit=np.maximum(.448,norm(guide-p[:,35])-.025*opening)
        guide=p[:,35]+unit(v)*np.minimum(length,limit)[:,None]
    follow_hand(x,p,14,rear,np.zeros(len(h)))
    follow_hand(x,p,37,guide,opening,w.family=='staff')
    tail=tail+back
    tail=np.minimum(tail,g[:,0]+back-w.ends[0]-.055)
    m[:]=m@spin(0,c[:,TWIST],0)
    # Shorten the feed smoothly when a low pass is constrained by the ground.
    low=w.floor(x);down=(-axis[:,1]).clip(0)
    cap=np.maximum(0,low-.009)/np.maximum(.0001,down)
    # A short radius of curvature keeps the outgoing shaft velocity continuous.
    radius=.065
    excess=np.maximum(0,tail-cap)
    margin=np.maximum(0,radius-abs(tail-cap))
    tail-=excess+margin*margin/(4*radius)
    o+=tail[:,None]*axis
    for dst,src in zip(x,base):dst[~c.any(1)]=src[~c.any(1)]
    return x
def reference(w,e):
    route=e['route']
    if w.family in ('spear','banner'):
        if route=='atk_front':return ['nio17',.56,1.14,1.84]
        if route=='atk_dash':return ['refn53',.45,1.31,2.25]
        if 'whirlwind' in route:return ['nio18',.39,2.56,3.72]
        if 'sweep' in route:return ['nio18',.8,2.48,3.15]
        if 'rise' in route or 'jump' in route:return ['nio19',.34,1.28,2.04]
        return ['nio40',.48,1.46,2.45]
    if w.family=='staff':
        if 'jump' in route or route in ('atk_dash','atk_rise','atk_sneak_rise'):return ['soloStaff',.04,.51,1.67]
        return ['takeSweep',0,.81,1.51]
    if 'whirlwind' in route:return ['refn65',1.42,2.53,3.5]
    return ['e36',.94,1.83,2.7]

def write_event(w,e,x,c):
    evt=e['event'];tick=evt['tick'];k=e['route'];h,q,o,m=x
    tip=w.tip(x,evt['face'])
    # A hook's cutting span begins on the inner blade, not in the handle.
    local={'scythe':[0,1.37,.118],'staff':[0,.90,0]}.get(w.family,[0,1.,0])
    start=o+mul(m,local)
    evt.update(reach=float(tip[tick,2]),base=start.tolist(),trajectory=tip.tolist())
    e['videoCue']=reference(w,e)
    if w.family in ('spear','banner'):
        e['method']='release' if c[:,OPEN].max()>.5 else 'slide'
    else:
        e['method']='seal' if c[:,OPEN].max()>.5 else 'staff' if w.family=='staff' else 'reap' if k=='atk_reap' else 'crescent'
        evt['element']='tide' if w.family=='staff' else 'ember'
        evt['palm']=points(x)[:,37].tolist()
        evt['arcRoot']=(o+mul(m,[0,1.455,.12] if w.family=='scythe' else [0,1.,0])).tolist()

def grade(w,parts,b,z,c):
    h,q,o,m=z
    if w.floor(z).min()<-.0004:return 99999
    n=len(h);t,p,r,o,m,_=sample_glb(np.arange(n)/120,points(z),q,{key:np.column_stack([o,quat(m)])},{},True)
    hit=contacts(parts,p,r,o,m)
    count=len(set().union(*hit.values()))
    if np.min((m[:,1]@w.hull.T).min(1)+o[:,1])<-.0004:return 99999
    return count

def choose(w,parts,x,e,c,row):
    # Reduce embellishments on constrained passes. Retain the long feed,
    # endpoint velocity, grip release and the original steps independently.
    transition=e['transition'];n=size(x)
    mask=window(np.arange(n),1,min(14,n*.27),max(n-15,n*.73),n-2) if transition else np.ones(n)
    z=transform(w,x,c);cost=grade(w,parts,x,z,c)
    if cost<=row['crossingSamples']:return z,c
    best=cost,c,z
    for axes,strength in [([TWIST,REAR,GUIDE],.18),([BODY,TURN,PITCH,SWING,TWIST,REAR,GUIDE],.12),
                          ([BODY,TURN,PITCH,SWING,TWIST,REAR,GUIDE,TAIL,FEED],0.)]:
        if TAIL in axes and not transition and w.family in ('spear','banner'):continue
        alt=c.copy();alt[:,axes]*=1-(1-strength)*mask[:,None]
        trial=transform(w,x,alt)
        cost=grade(w,parts,x,trial,alt)
        if cost<best[0]:best=cost,alt,trial
        if cost<=row['crossingSamples']:break
    return best[2],best[1]

def settle_elbows(w,parts,z,c,e,locked):
    # Rotate a bent elbow about its shoulder / wrist chord. This keeps the
    # knuckles and blade exactly on the authored path, even near a reversal.
    h,q,o,m=z;n=len(h);p=points(z)
    j=14
    angle=section(unit(p[:,j]-p[:,j-1]),q[:,j,:,0])
    if angle.max()<76:return z
    t=np.arange(n);start=4*e.get('entry',[0,0,0])[2]+1
    free=window(t,start,start+10,n-12,n-2)
    if locked:
        free*=quint(np.min(np.abs(t[:,None]-np.array(sorted(locked))),axis=1)/12)
    base=p[:,12];end=p[:,14];elbow=p[:,13]
    arm=unit(end-base);pole=project(elbow-base,arm)
    target=-q[:,14,:,0]
    theta=np.arctan2(dot(arm,np.cross(pole,target)),dot(pole,target))
    factor=ease((angle-54)/35)*ease((norm(end-base)-.04)/.09)
    bend=filtered(theta.clip(-1.16,1.16)*factor,3.0)*free
    if abs(bend).max()<.04:return z
    center=base+dot(elbow-base,arm)[:,None]*arm
    radius=norm(elbow-center)
    oldSpeed=norm(np.diff(elbow,axis=0)).max()
    oldChange=section(q[1:,13,:,0],q[:-1,13,:,0]).max()
    original=grade(w,parts,z,z,c)
    options=[bend,bend*.52]
    if angle.max()>93:
        wide=filtered(theta.clip(-1.16,1.16),3.5)*free
        options+=[wide*.57,wide*.3,wide*.15]
    for correction in options:
        aimed=center+radius[:,None]*rotate(arm,pole,correction)
        lower=unit(end-aimed)
        if norm(np.diff(aimed,axis=0)).max()>oldSpeed+.002:continue
        if section(lower[1:],lower[:-1]).max()>oldChange+1:continue
        if section(lower,-target).max()>=angle.max()-.4:continue
        trial=copy7(z)
        for k,direction in [(12,unit(aimed-base)),(13,lower)]:
            trial[1][:,k]=aim(q[:,k,:,0],direction)@q[:,k]
        if grade(w,parts,z,trial,c)>original:continue
        # A better forearm axis should not introduce a large half-frame miss.
        def half_error(pose):
            h,q,o,m=pose
            _,pp,rr,oo,mm,_=sample_glb(np.arange(n)/120,points(pose),q,{key:np.column_stack([o,quat(m)])},{},True)
            return norm(grips((pp[:,1],rr,oo,mm),w)[1::2,0][:,[0,2]]).max()
        if half_error(trial)>half_error(z)+.00012:continue
        return trial
    return z

def preserve_channels(doc,stem,source,all_nodes):
    # An identical planted foot can otherwise select a different sole vertex
    # after a second quaternion conversion. Keep unedited channels byte-exact.
    meta,data,offset=filedata('B',named(stem,'C'))
    target=doc.doc['animations'][-1]
    for old,new in zip(source['channels'],target['channels'],strict=True):
        assert old['target']==new['target']
        node=old['target']['node']
        if not all_nodes and node not in (0,1,7,8,9,10,30,31,32,33):continue
        s=source['samplers'][old['sampler']]
        sampler=target['samplers'][new['sampler']]
        for slot in ('input','output'):
            a=meta['accessors'][s[slot]]
            buf=meta['bufferViews'][a['bufferView']]
            val=np.frombuffer(data,'<f4',buf['byteLength']//4,offset+buf['byteOffset'])
            sampler[slot]=doc.array(val.reshape(a['count'],-1))

def build_d(stem):
    w,parts=setup(stem);before=load(path(stem,'C'));old=json.loads((CROOT/(stem+'-audit.json')).read_bytes())
    digest=sha(path(stem,'C'));assert old['hashes']['C']==digest
    doc=w.doc('B',digest);doc.doc['asset']=before['asset']
    root=doc.doc['asset']['extras']
    root.update(stage='D',revision=14,motionParent=digest)
    scores={};public={};count=0
    locked=defaultdict(set)
    for a in before['animations']:
        link=a['extras']
        if link.get('combo'):
            locked[link['attack']].update([link['depart'],link['depart']+1])
            locked[link['target']].update([link['resume']-1,link['resume']])
    for i,a in enumerate(before['animations']):
        e=a['extras'];k=a['name'];link=e['transition'];route=e['route']
        x,_=read_stage(w,'C',k);n=size(x);e['revision']=14
        c=link_motion(e,scores) if link else score_motion(w,e)
        row=old['transitions'][k] if link else old['public'][route]
        z=x
        if np.any(c):
            c.flags.writeable=False
            z,c=choose(w,parts,x,e,c,row)
            z=settle_elbows(w,parts,z,c,e,locked[k])
            if e['event']:write_event(w,e,z,c)
            if c[:,OPEN].max()>1e-7:e['guideOpen']=c[:,OPEN].round(7).tolist()
            count+=1
        if link:
            if e.get('combo'):
                first=part(public[e['attack']],slice(e['depart'],e['depart']+2))
                last=part(public[e['target']],slice(e['resume']-1,e['resume']+1))
                for idx,(dst,v,u) in enumerate(zip(z,first,last)):
                    dst[:2]=v;dst[-2:]=u+(e['delta'] if idx in (0,2) else 0)
        else:
            scores[k]=c;public[k]=z
        items={};emit(items,w.key,z[2],z[3])
        doc.take(k,np.arange(n)/120,(points(z),z[1]),items,e)
        preserve_channels(doc,stem,a,not np.any(c))
        if i%40==0:print(stem,i,'adjusted',count,flush=True)
    w.save(doc,'D')
    filedata.cache_clear()

if __name__=='__main__':
    mode,stem=sys.argv[1:]
    if mode not in ('build','complete','audit') or stem not in FAMILIES:raise ValueError((mode,stem))
    if mode in ('build','complete'):build_d(stem)
    if mode in ('audit','complete'):
        from poles_d_audit import audit_d
        audit_d(stem)

