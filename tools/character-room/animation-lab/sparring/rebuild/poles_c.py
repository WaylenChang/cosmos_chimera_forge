"""C sibling. Continuous two-arm solve over the pinned B bank, in metres at 120 Hz."""
from poles_clearance import *
CROOT=WORKP/'C'

def filtered(v,sigma):
    return smooth(v,sigma,axis=0,mode='nearest')

def project(v,d):
    return unit(v-dot(v,d)[...,None]*d)

def rotate(u,v,angle):
    return v*np.cos(angle)[...,None]+np.cross(u,v)*np.sin(angle)[...,None]

def wrist_rotation(v,axis):
    return np.stack([v,np.cross(axis,v),axis],axis=2)

def reach(o,shoulders,hands,free):
    for _ in range(5):
        for base,offset in zip(shoulders,hands):
            v=o+offset-base
            excess=norm(v)-.453
            o-=unit(v)*(free*excess.clip(0))[:,None]

def elbow_fit(p,j,s,goal,wrist,x,w,pole,guide,free):
    h,q,o,m=x;axis=m[:,:,1];base=p[:,j-2]
    d=norm(goal-base);u=unit(goal-base)
    span=(.24**2-.223**2+d*d)/(2*np.maximum(.001,d))
    center=base+span[:,None]*u
    radius=np.sqrt(np.maximum(0,.24**2-span**2))[:,None]
    old=project(pole,u)
    # Solve the bend plane on a circle around the shoulder-to-wrist chord.
    # Track the continuous arm curve, including near extension and on reversals.
    pole=project(mix(old,filtered(old,2.8),free),u)
    angles=np.deg2rad(np.arange(-140,141,10))
    paths=rotate(u[:,None],pole[:,None],angles[None,:])
    elbows=center[:,None]+radius[:,None]*paths
    fore=unit(goal[:,None]-elbows)
    align=dot(fore,wrist[:,None,:,0]*s)
    cost=.95*(1-align)+3.6*np.maximum(0,.4-align)**2
    cost+=.55*(1-dot(paths,guide[:,None]))
    for t,r in ((.19,.065),(.48,.072),(.81,.08),(1.15,.085),(1.52,.096),(1.82,.1)):
        arm=goal[:,None]*(1-t)+elbows*t if t<1 else elbows*(2-t)+base[:,None]*(t-1)
        v=arm-o[:,None];l=axis[:,None]
        lateral=norm(v-l*dot(v,l).clip(*w.ends)[:,:,None])
        cost+=24000*(r-lateral).clip(0)**2
        if .45<t<1.55:
            v=mul(transpose(q[:,4])[:,None],arm-p[:,None,4])
            cost+=27*(1-np.sqrt((v[:,:,0]/.218)**2+(v[:,:,2]/.178)**2+(v[:,:,1]/.34)**2)).clip(0)**2
            cost+=3000*(.151-norm(arm-p[:,None,6])).clip(0)**2
        cost+=5500*(.074-arm[:,:,1]).clip(0)**2
    delta=angle_path(cost,angles,free,2.2)
    return center+radius*rotate(u,pole,delta)

def solve(x,base,w,free,stations,guideWeight=0.,strength=.72,repair=False):
    h,q,o,m=x;axis=m[:,:,1];p=points(base)
    change=aim(base[3][:,:,1],axis)
    arms=[];touched=free>0
    def edge(v):
        if repair:
            # Recover a continuous wrist and elbow tangent from the actual cut.
            for z in (v,v[::-1]):
                k=min(10,len(v)//3);t=np.arange(k)
                follow=z[1]+(z[1]-z[0])*((t-1)*np.exp(-np.maximum(0,t-2)/3))[:,None]
                z[:k]=unit(mix(follow,z[:k],ramp(t,1,k-1)))
        return v
    for i,(j,s) in enumerate(HANDS):
        guide=unit(.76*s*q[:,4,:,0]-.84*q[:,4,:,1]-.12*q[:,4,:,2])
        v=project(mul(change,q[:,j,:,0]),axis)
        if np.ndim(guideWeight):
            aligned=project(mul(q[:,4],[-.38*s,.36,.93]),axis)*s
            v=unit(mix(v,aligned,guideWeight))
        t=np.unwrap(np.arctan2(dot(v,m[:,:,2]),dot(v,m[:,:,0])))
        v=rotate(axis,m[:,:,0],-mix(t,filtered(t,3.),free))
        pole=p[:,j-1]-p[:,j-2]
        pole=project(pole,unit(p[:,j]-p[:,j-2]))
        if repair:v=project(edge(v),axis);pole=edge(pole)
        bias=guideWeight*free
        pole=unit(mix(pole,guide,bias))
        arms.append([j,s,v,guide,pole,stations[:,i,None]*axis])
    for iteration in range(2):
        offsets=[st-off(wrist_rotation(v,axis),s,w.radius) for j,s,v,guide,pole,st in arms]
        reach(o,[p[:,12],p[:,35]],offsets,free)
        for arm,offset in zip(arms,offsets):
            j,s,v,guide,pole,st=arm
            start=p[:,j-2];goal=o+offset
            wrist=wrist_rotation(v,axis)
            elbow=elbow_fit(p,j,s,goal,wrist,x,w,pole,guide,free)
            upper=unit(elbow-start);lower=unit(goal-elbow)
            if not iteration:
                # Roll around the shaft, never across it. Keep the mirrored thumb axes.
                tangent=project(lower*s,axis)
                angle=np.arctan2(dot(axis,np.cross(v,tangent)),dot(v,tangent))
                angle=filtered(angle,3.)
                arm[2]=rotate(axis,v,free*np.clip(angle*strength,-1.8,1.8))
                arm[4]=project(elbow-start,unit(goal-start))
            else:
                q[:,j-2]=basis(s*upper,s*unit(np.cross(lower,upper)))
                q[:,j-1]=aim(wrist[:,:,0]*s,lower)@wrist
                for k in (j-2,j-1):
                    old=base[1][:,k]
                    keep=aim(old[:,:,0],q[:,k,:,0])@old
                    if repair:
                        ref=base[1][:,k].copy()
                        for v in (ref,ref[::-1]):
                            span=min(9,len(h)//3)
                            v[1:span]=blend(np.repeat(v[1:2],span-1,axis=0),
                                            np.repeat(v[span:span+1],span-1,axis=0),np.arange(span-1)/(span-1))
                        keep=aim(ref[:,:,0],q[:,k,:,0])@ref
                    q[:,k]=blend(keep,q[:,k],free)
                digits(q,j,s,wrist,axis,w.radius)
    for dst,src in zip(x,base):dst[~touched]=src[~touched]

def recovery(base,w,e,delay=0):
    x=copy7(base);h,q,o,m=x;p=points(x)
    t=np.arange(size(x))-(size(x)-209)
    # Fade in after the last cancellable angular velocity sample. Let the rear
    # hand guide the head across the body while the other hand opens the lever.
    start=107 if w.family=='hammer' else 103
    free=window(t,start,start+20,188,206)
    close=quint((t-start)/(50+delay))
    settle=quint((t-158)/46)
    mid=(p[:,12]+p[:,35])*.5
    st=grips(x,w)[:,:,1]
    st[:,1]=mix(st[:,1],-.15+(.15+w.hold[1])*quint((t-start-1)/(65+delay)),free)
    opening=mix(np.array([[-.4,-.33,.86]]),np.array([[-.982,.08,.19]]),close)
    target=unit(mix(opening,np.array([[-.84,.51,.15]]),settle))
    direction=unit(mix(m[:,:,1],mul(q[:,4],target),free))
    center=o+m[:,:,1]*grips(x,w)[:,:,1].mean(1)[:,None]
    rest=col(-.088*(1-close)+.04*np.sin(np.pi*close),-.07-.054*close,.322-.064*close)
    center=mix(center,mid+mul(q[:,4],rest),free)
    m[:]=aim(m[:,:,1],direction)@m
    o[:]=center-st.mean(1)[:,None]*direction
    solve(x,base,w,free,st,window(t,start+3,124,194,205),.85)
    if w.family=='axe':
        # Turn the flat past the right sleeve as the weapon drops to its carry.
        m[:]=m@spin(0,10*window(t,160,187,198,206),0)
    return x

def roll(base,w,e,mode):
    x=copy7(base);h,q,o,m=x;p=points(x)
    t=np.arange(size(x))
    st=grips(base,w)[:,:,1]
    # Tuck the haft across the upper ribs, clear of the knee still driving the roll.
    # Tilt it in world space near the ground. The off-axis blade stays in the floor test.
    free=window(t,18,41,139,173)
    if 'backward' in e['route']:free=window(t,22,60,158,196)
    chest=q[:,4];anchor=(p[:,12]+p[:,35])*.5
    a=mode%3
    local=[[-1,.09,.035],[-1,-.045,.09],[-1,.31,.09]][a]
    target=mul(chest,unit(np.array(local)))
    # Preserve some changes in yaw and pitch from each weapon's own roll.
    direction=unit(mix(target,m[:,:,1],.13))
    center=o+st.mean(1)[:,None]*m[:,:,1]
    front=.271 if mode<3 else .306
    load=anchor+mul(chest,[0,.23 if mode<3 else .225,front])
    center=mix(center,load,free)
    direction=unit(mix(m[:,:,1],direction,free))
    m[:]=aim(m[:,:,1],direction)@m
    o[:]=center-st.mean(1)[:,None]*direction
    if w.family in ('staff','scythe','spear','banner'):
        # While tucked, lead with the weapon head and shift the butt away from the shin.
        st-=free[:,None]*dict(staff=.086,scythe=.124,spear=.16,banner=.105)[w.family]
        o[:]=center-st.mean(1)[:,None]*direction
    for _ in range(6):
        low=(m[:,1]@w.hull.T).argmin(1)
        lever=mul(m,w.hull[low])-m[:,:,1]*st.mean(1)[:,None]
        delta=(.047-w.floor(x)).clip(0)*free
        torque=np.cross(lever,[0,1,0])
        rot=R.from_rotvec(filtered(torque*delta[:,None]/(.073+dot(torque,torque))[:,None],2.0)*free[:,None]).as_matrix()
        m[:]=rot@m
        center[:,1]+=filtered(delta*.23,2)*free
        o[:]=center-st.mean(1)[:,None]*m[:,:,1]
    m[:]=blend(m,median_smooth(m,2.6),free)
    center[:,1]+=filtered((.022-w.floor(x)).clip(0),2.1)*free
    o[:]=center-st.mean(1)[:,None]*m[:,:,1]
    solve(x,base,w,free,st,free*.85,.83)
    return x

def motion_cost(x):
    h,q,o,m=x;p=points(x)
    b=[];a=[];f=[]
    for j,s in HANDS:
        direction=unit(p[:,j]-p[:,j-1])
        b.append(section(direction,s*q[:,j,:,0]).max())
        u=unit(p[:,j]-p[:,j-2]);pole=project(p[:,j-1]-p[:,j-2],u)
        a.append(section(pole[1:],pole[:-1]).max())
        rel=transpose(q[:,j-1])@q[:,j]
        f.append(np.degrees(R.from_matrix(rel[1:]@transpose(rel[:-1])).magnitude()).max())
    return np.array([max(b),max(a),max(f),max(norm(np.diff(p[:,[13,36]],axis=0)).ravel())*1000])

def setup(stem):
    w=Weapon(stem)
    w.ends=w.vertices[:,1].min(),w.vertices[:,1].max()
    return w,mesh(w)
def adjust(base,w,free,style,link):
    x=copy7(base);h,q,o,m=x
    st=grips(base,w)[:,:,1]
    if style in (1,3):
        # Fair the two palm stations around the moving centre of the grip.
        # The same timing and inertial excursion are retained at both ends.
        center=o+st.mean(1)[:,None]*m[:,:,1]
        center=mix(center,filtered(center,2.7),free)
        st=mix(st,filtered(st,2.7),free)
        m[:]=blend(m,median_smooth(m,2.4),free)
        o[:]=center-m[:,:,1]*st.mean(1)[:,None]
    if style>=2:
        pivot(x,w,free)
    solve(x,base,w,free,st,.19 if style in (0,2) else .59,.82,link)
    return x
def carried(base,w,free,style):
    x=copy7(base);h,q,o,m=x
    n=len(h);t=np.arange(n)
    p=points(base)
    st=grips(x,w)[:,:,1]
    chest=q[:,4];anchor=(p[:,12]+p[:,35])*.5
    v=mul(transpose(chest),o+st.mean(1)[:,None]*m[:,:,1]-anchor)
    u=mul(transpose(chest),m[:,:,1])
    s=window(t,1,8,n-9,n-2)
    # Give the leading hand room outside the ribs. Damp one-frame inversions in the shoulder frame.
    v=mix(v,filtered(v,3.3),s)
    v[:,2]+=s*(.235-v[:,2]).clip(0,.18)*.68
    m[:]=aim(m[:,:,1],mul(chest,unit(mix(u,filtered(u,3.3),s))))@m
    o[:]=anchor+mul(chest,v)-m[:,:,1]*st.mean(1)[:,None]
    # Roll into the new plane with the elbow outside of the rib cage.
    solve(x,base,w,free,st,free*(.97 if style else .75),.75,True)
    return x
def soften(base,w,free,radius=6):
    x=copy7(base);p=points(x);h,q,o,m=x
    st=grips(x,w)[:,:,1]
    # Smooth only the splice, keeping the original central frames.
    t=np.arange(len(h));dist=np.minimum(t,len(t)-t-1)
    active=1-ramp(dist,radius*.4,radius*2.8)
    solve(x,base,w,free*active,st,.19,.72,True)
    return x
def distance(row):
    return sum(v['actualMm'] for v in row['shoes'].values())

def evaluate(w,x,parts,reference,old):
    if norm(grips(x,w)[:,:,[0,2]]).max()>.000008:return
    c,g,f,d,y=check(w,x,parts)
    if (c>reference['crossingSamples'] or g>max(1.75,reference['midGripMm']+.01)
        or f<min(reference['minWeaponMm'],0)-.002 or d>distance(reference)+.01
        or y<min(reference['minBodyMm'],0)-.02):return
    arm=motion_cost(x)
    if np.any(arm>np.maximum([86,19,20,93],old*[1.,1.085,1.025,1.1]+.1)):return
    # The angular measures are per native sample. The readback uses half steps too.
    gain=(reference['crossingSamples']-c)*1.5+(reference['midGripMm']-g)*3
    gain+=np.dot(np.maximum(old,[65,8,8,55])-np.maximum(arm,[65,8,8,55]),[.16,.14,.16,.03])
    gain+=max(0,-reference['minWeaponMm'])-max(0,-f)+.08*(distance(reference)-d)
    if gain>.18:return float(gain),dict(contacts=c,midGrip=g,arm=arm.tolist(),floor=f)

def build(stem):
    w,parts=setup(stem)
    data=json.loads((WORKP/(stem+'-audit.json')).read_bytes())
    for stage,digest in data['hashes'].items():assert sha(path(stem,stage))==digest
    parent=data['hashes']['B'];before=load(path(stem,'B'))
    doc=w.doc('B',parent)
    doc.doc['asset']=before['asset']
    root=doc.doc['asset']['extras']
    root.update(stage='C',revision=13,motionParent=parent)
    protected=defaultdict(set);log={};chosen={}
    for a in before['animations']:
        e=a['extras']
        if e.get('combo'):
            protected[e['attack']].update([e['depart'],e['depart']+1])
            protected[e['target']].update([e['resume']-1,e['resume']])
        if e.get('entry') and 'roll' not in e['route']:
            other=next(w.slot(k) for k,r in w.rows.items() if r['id']==e['entry'][0])
            for key in (a['name'],other):protected[key].update(range(e['entry'][2]*4+1))
    # Evaluate each shared roll prefix as one unit. Only the suffix may differ.
    for k in [k for k in w.attacks if 'roll' in k]:
        x,e=read_stage(w,'B',w.slot(k))
        adv=next(name for name,b in w.rows.items() if b['id']==e['entry'][0])
        y,ae=read_stage(w,'B',w.slot(adv))
        rows=[data['public'][name]['B'] for name in (adv,k)]
        if max(r['crossingSamples'] for r in rows)<8:continue
        high=0;best=None
        for mode in [0,3,1]:
            trial=[roll(y,w,ae,mode),roll(x,w,e,mode)]
            for left,right in zip(*trial):right[:85]=left[:85]
            decisions=[evaluate(w,z,parts,r,motion_cost(b)) for z,r,b in zip(trial,rows,(y,x))]
            if all(decisions) and sum(d[0] for d in decisions)>high:
                high=sum(d[0] for d in decisions)
                best=trial,decisions,mode
                if decisions[0][1]['contacts']==0:break
        if best:
            for name,result,info in zip((adv,k),best[0],best[1]):
                chosen[name]=result
                log[w.slot(name)]=dict(method='roll'+str(best[2]),**info[1])
        print(stem,k,'roll accepted',bool(best),flush=True)
    for ix,a in enumerate(before['animations']):
        e=a['extras'];k=a['name'];route=e['route'];link=e['transition']
        row=data['transitions'][k] if link else data['public'][route]['B']
        base,_=read_stage(w,'B',k)
        n=size(base);t=np.arange(n)
        stops={0,1,n-2,n-1}|protected[k]
        if e['event']:stops.update(range(e['event']['tick']-1,e['event']['tick']+2))
        free=quint(np.min(abs(t[:,None]-np.array(sorted(stops))),axis=1)/min(10,n*.14))
        x=chosen.get(route,base)
        high=0
        def consider(method,trial):
            nonlocal x,high
            score=evaluate(w,trial,parts,row,old)
            if score and score[0]>high:
                high=score[0];x=trial;log[k]=dict(method=method,**score[1])
        if not link and 'roll' in route:pass
        elif not link and route in ('atk_whirlwind','atk_whirlwind_finish') and w.family in ('axe','hammer'):
            old=motion_cost(base);consider('braking',recovery(base,w,e))
        elif row['contacts'] or max(row['wristDeg'])>78 or row['midGripMm']>1.35 or max(row['elbowStepDeg'])>9:
            old=motion_cost(base)
            consider('fair',adjust(base,w,free,1,link))
            if not high or log[k]['contacts'] or log[k]['arm'][0]>100 or log[k]['midGrip']>3.3:
                consider('seat',adjust(base,w,free,0,link))
            if (row['contacts'] and (not high or log[k]['contacts'])):
                consider('pivot',adjust(base,w,free,3,link))
            if link and (not high or log[k]['arm'][0]>98 or log[k]['contacts'] or log[k]['midGrip']>2.8):
                consider('carry',carried(base,w,free,0))
                if not high or log[k]['contacts']>4 or log[k]['arm'][0]>112:
                    consider('outboard',carried(base,w,free,1))
                if not high or log[k]['midGrip']>2.8:
                    consider('splice',soften(base,w,free))
        if route=='atk_whirlwind_finish' and w.family in ('spear','banner'):
            old=motion_cost(base)
            trial=friction10(x,action='transfer')
            trial[1][:,[7,8,9,30,31,32]]=blend(x[1][:,[7,8,9,30,31,32]],trial[1][:,[7,8,9,30,31,32]],free)
            consider('pivotFoot',trial)
        lock=sorted(stops)
        assert gap(part(x,lock),part(base,lock),0)<.000001,(k,lock[:3])
        if x is not base:
            if e['event']:
                evt=e['event'];tip=w.tip(x,evt['face'])
                evt.update(trajectory=tip.tolist(),reach=float(tip[evt['tick'],2]),
                    base=(x[2]+(.4 if w.family in ('axe','hammer') else .75)*x[3][:,:,1]).tolist())
            e['hips']=x[0].tolist()
        e['revision']=13
        items={};emit(items,w.key,x[2],x[3])
        doc.take(k,t/120,(points(x),x[1]),items,e)
        if ix%25==0:print(stem,ix,len(log),'accepted',flush=True)
    w.save(doc,'C')
    dump(CROOT/(stem+'-edits.json'),log)

if __name__=='__main__':
    stage,stem=sys.argv[1:]
    if stage in ('build','complete'):build(stem)
    if stage in ('audit','complete'):
        from poles_c_check import verify
        verify(stem)
    if stage not in ('build','audit','complete'):raise ValueError(stage)
