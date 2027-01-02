"""Refine only verified A banks. No sword motion or timing is copied."""
from poles import *

def read_stage(w,stage,key):
    t,p,q,it,e=get('B',named(w.stem,stage),key)
    a=it[w.key]
    return (p[:,1],q,a[:,:3],matrix(a[:,3:7])),e

def states(k):
    if k in defence:return 'guard','guard'
    if k in ('adv_run','adv_walk','adv_sneak','adv_crouch'):return k[4:],k[4:]
    if k=='atk_whirlwind_loop':return 'spin','spin'
    if k=='atk_whirlwind_start':return 'low','spin'
    if k=='atk_whirlwind_finish':return 'spin','low'
    if k.startswith('atk_dash'):return 'run','low'
    if k=='atk_rise':return 'crouch','low'
    if k=='atk_sneak_rise':return 'sneak','low'
    return 'low','low'

PORTS=dict(low='adv_idle',guard='def_guard',run='adv_run',walk='adv_walk',sneak='adv_sneak',
           crouch='adv_crouch',spin='atk_whirlwind_loop')
def blendpose(a,b,u):
    return tuple((blend if j in (1,3) else mix)(v,z,u) for j,(v,z) in enumerate(zip(a,b)))

def median_smooth(m,sd):
    qs=quat(m)
    return matrix(smooth(qs,sd,axis=0,mode='nearest'))

def stepped(x,goals,amount):
    p=points(x);h,q,o,m=x
    # Preserve headroom for both legs when the support target would hyperextend the knee.
    drop=np.zeros(len(h))
    for foot,g in zip(feet,goals):
        d=p[:,foot-2]-g
        drop=np.maximum(drop,d[:,1]-np.sqrt(np.maximum(.04,.704**2-dot(d*Z,d*Z))))
    dy=np.minimum(.092,smooth(maximum_filter1d(drop,5),1.5))*amount
    h[:,1]-=dy;o[:,1]-=dy
    return legs10(x,goals,amount)

def protect(x,w,st,weight):
    h,q,o,m=x;p=points(x)
    # Displace the shaft off the torso, face, knees and boots in the actual tool frame.
    axis=m[:,:,1];lo,hi=w.vertices[:,1].min(),w.vertices[:,1].max()
    for _ in range(3):
        correction=np.zeros_like(o)
        for i,rad in ((1,.178),(3,.187),(4,.177),(6,.153),(8,.102),(31,.102),(9,.123),(32,.123)):
            v=p[:,i]-o
            delta=axis*dot(axis,v).clip(lo,hi)[:,None]-v
            correction+=unit(delta)*np.maximum(0,rad-norm(delta))[:,None]
        o+=smooth(limit9(correction,.057),2,axis=0)*weight[:,None]
    # Pivot about the moving grip instead of lifting the entire performer through contact.
    for _ in range(3):
        gap=np.maximum(0,.008-w.floor(x))*weight
        pivot=o+axis*st.mean(1)[:,None]
        low=(m[:,1]@w.hull.T).argmin(1)
        lever=o+mul(m,w.hull[low])-pivot
        turn=np.cross(lever,[0,1,0])
        angle=np.minimum(.20,gap/np.maximum(.1,norm(turn)))
        rot=R.from_rotvec(smooth(unit(turn)*angle[:,None],2,axis=0)).as_matrix()
        o[:]=pivot+mul(rot,o-pivot)
        m[:]=rot@m

def shift_load(x,w):
    p=points(x);h,q,o,m=x
    body=.47*h+.24*p[:,4]+.10*p[:,6]+.055*(p[:,8]+p[:,31])+.04*(p[:,14]+p[:,37])
    return (54*body+w.kg*(o+w.com*m[:,:,1]))/(54+w.kg)

def match_loaded(x,w):
    p,v,y=support(x)
    # Lead toe-off by 130 ms. Only shift weight during overlapping contact.
    lean=np.zeros_like(x[0]);t=np.arange(size(x))
    for j,i in enumerate(feet):
        for begin,end in ranges9(y[:,j]>.017):
            if end-begin<8 or begin<14 or y[begin-1,1-j]>.017:continue
            v=(p[begin-1,41-i]-p[begin-1,i])*Z
            com=shift_load(x,w)[begin-1]
            fraction=dot(com-p[begin-1,i],v)/max(.001,dot(v,v))
            lean+=window(t,begin-17,begin-2,begin+1,begin+18)[:,None]*max(.57-fraction,0)*v
    lean=limit9(lean,.055)
    x[0][:]+=lean;x[2][:]+=lean
    legs10(x,[p[:,j] for j in feet],np.clip(norm(lean)*600,0,1))

def approach(w,k,x,hit):
    h,q,o,m=x;t=np.arange(len(h));n=len(t);u=t/(n-1)
    control=grips(x,w)[:,:,1]
    lag=np.sqrt(w.I/w.brake)*HZ
    active=window(u,.01,.13,.86,.99)
    if k in gaits:
        # Infer the travel missing from an in-place gait using the lower shoe's material velocity.
        p,v,y=support(x)
        i=y[:-1].argmin(1);speed=np.array([slips(b) for b in v])[i,t[:-1],2]
        stride=np.clip(-np.median(speed)*n,.1,4.5)
        h[:,2]+=stride*u;o[:,2]+=stride*u
    if 'jump' in k:
        # Re-time the first airborne rotation separately from the root's vertical travel.
        onset=96;touch=172
        if k.endswith(('right','left')):
            clock=t-5.6*window(t,76,96,105,135)
            alt=sample7(x,clock)
            o[:]=alt[2]+h-alt[0];q[:]=alt[1];m[:]=alt[3]
            control=interpolate(clock,control)
        p=points(x);hips=h.copy()
        weight=bell(t,touch-4,touch+18,touch+49)
        hips[:,1]+=.022*bell(t,145,169,182)-(.046+.003*w.kg)*weight
        if k=='atk_jump':
            # Extend before landing. The old crouched knee hit the floor before either tread.
            hermite(hips[:,1],t,[141,162,172,191,206,236],[.847,.672,.55,.541],[-1.98,-1.78,0,.1])
        hips[:,2]-=.018*weight
        tilt=3.2*bell(t,69,81,99)+3.6*weight
        torso=1.65*bell(t,74,88,109)+(2.1+lag*.048)*bell(t,171,195,222)
        carry10(x,hips,tilt,torso,-1.8*m[:,0,1]*weight)
        goals=[]
        for j,i in enumerate(feet):
            g=p[:,i].copy();base=shoeBase(q,i)+.002
            a=window(t,74,89,onset,110);b=window(t,152,171,192,213)
            g[:,1]=mix(g[:,1],base+np.maximum(t-onset,0)*.017,a)
            g[:,1]=mix(g[:,1],base+np.maximum(touch+j*2-t,0)*.016,b)
            goals.append(g)
        if k=='atk_jump':
            for j,i in enumerate(feet):
                wgt=window(t,151,169,204,228)
                fixed=goals[j].copy()
                fixed[:,1]=shoeBase(q,i)+.002+np.maximum(touch+2*j-t,0)*.016
                fixed[:,[0,2]]=p[188,i,[0,2]]
                goals[j]=mix(goals[j],fixed,wgt)
        stepped(x,goals,window(t,73,84,107,117)+window(t,144,157,212,231))
    if hit:
        # Retain the original attack clock. Share the loaded braking impulse along the chain.
        impulse=bell(t,hit-lag*.9,hit+lag*.26,hit+lag*1.15)*active
        slow=bell(t,hit+lag*.1,hit+lag*.54,hit+lag*1.65)*active
        p=points(x)
        carry10(x,h.copy(),(1+w.kg*.31)*impulse,2.3*slow,-m[:,0,1]*slow*1.7)
        legs10(x,[p[:,i] for i in feet],active)
        # Carry the working point through impact. Align the actual offset head to the projected tangent.
        axis=m[:,:,1];pivot=o+axis*control.mean(1)[:,None]
        if w.family in ('axe','hammer','scythe'):
            tangent=np.gradient(smooth(o+axis*w.work[1],2,axis=0),axis=0)
            local=mul(transpose(m),tangent)
            angle=np.arctan2(local[:,0],local[:,2])
            if w.family!='scythe':angle=(angle+np.pi/2)%np.pi-np.pi/2
            ix=np.clip(t,hit-5,hit+5)
            correction=smooth(np.unwrap(angle[ix]),2)*bell(t,hit-32,hit,hit+29)
            m[:]=axisroll(m,correction)
        elif w.family=='spear' and ('dash' in k or 'whirlwind' in k or k=='atk_front'):
            m[:]=blend(m,aim(axis,broadcast(np.array([0.,0.,1.]),n))@m,.36*impulse)
            pivot[:,2]+=.032*impulse
        elif w.family=='banner':
            m[:]=axisroll(m,-.19*slow)
            pivot[:,1]+=.024*impulse
        elif w.family=='staff':
            pivot[:,2]+=.022*impulse
            m[:]=m@spin(2.8*slow,0,0)
        o[:]=pivot-m[:,:,1]*control.mean(1)[:,None]
    if k in defence:
        c=q[:,4];local=mul(transpose(c),m[:,:,1]);local[:,2]*=.08
        axis=mul(c,unit(local));m[:]=aim(m[:,:,1],axis)@m
        target=points(x)[:,4]+mul(c,col(0,-.09,.30))
        o+=.67*(target-o-axis*w.com)
    match_loaded(x,w)
    protect(x,w,control,np.ones(n))
    seat(x,w,control,True)
    x=adjust_floor(x)
    if k=='atk_jump':
        p=points(x);goals=[]
        for j,i in enumerate(feet):
            g=p[:,i].copy()
            g[:,1]=shoeBase(q,i)+.002+np.maximum(172+2*j-t,0)*.016
            goals.append(g)
        legs10(x,goals,window(t,163,171,234,245))
    return friction10(x)

def boundary(w,x,src,start,length=24):
    # Carry a common pose into and out of every stance. Solve in world space before reseating.
    sl=slice(None,length) if start else slice(-length,None)
    z=part(x,sl);i=0 if start else -1
    y=move(src,(z[0][i]-src[0][0])*Z)
    u=phase(length);s=1-ramp(u if start else 1-u,.03,1)
    a=same(part(y,0),length)
    st=mix(grips(z,w)[:,:,1],grips(a,w)[:,:,1],s)
    result=blendpose(z,a,s)
    # Grip transforms at a shared pose remain exact across a branch.
    seat(result,w,st)
    for old,new,target in zip(z,result,a):
        old[:]=new;old[i]=target[i]

def polish(x,w):
    # Re-solve the interior, keeping two velocity samples locked at each splice.
    h,q,o,m=z=copy7(x)
    edge=window(np.arange(len(h)),1,8,len(h)-9,len(h)-2)
    st=grips(x,w)[:,:,1]
    turn=R.from_matrix(m[1:]@transpose(m[:-1])).magnitude()
    bad=maximum_filter1d(np.r_[turn,0],size=9)>.38
    if bad.any():
        u=smooth(bad.astype(float),2.4)*edge
        center=o+m[:,:,1]*st.mean(1)[:,None]
        m[:]=blend(m,median_smooth(m,3.4),u)
        o[:]=mix(center,smooth(center,2.5,axis=0),u)-m[:,:,1]*st.mean(1)[:,None]
    # Include arms and thighs in the final shaft clearance step.
    for _ in range(2):
        p=points(z);axis=m[:,:,1]
        correction=np.zeros_like(o)
        for i,j,rad in [(7,8,.137),(30,31,.137),(12,13,.089),(35,36,.089),(13,14,.078),(36,37,.078)]:
            for f in (.12,.41,.72):
                v=p[:,i]*(1-f)+p[:,j]*f-o
                d=axis*dot(axis,v).clip(w.vertices[:,1].min(),w.vertices[:,1].max())[:,None]-v
                correction+=unit(d)*np.maximum(0,rad-norm(d))[:,None]
        o+=smooth(limit9(correction,.034),2,axis=0)*edge[:,None]
    protect(z,w,st,edge)
    seat(z,w,st,polish=True)
    for dst,ref in zip(z,x):dst[:2]=ref[:2];dst[-2:]=ref[-2:]
    return z

def load_public(w):
    digest=sha(path(w.stem,'A'))
    a=json.loads((WORKP/'play-A.json').read_bytes())[w.stem]
    assert a['hash']==digest and sorted(a['complete'])==sorted(map(w.slot,w.rows))
    src={};marks={};meta={};poses={}
    for k in w.rows:
        x,e=read_stage(w,'A',w.slot(k))
        assert e['id']==w.rows[k]['id']
        if e['event']:marks[k]=e['event']['tick']
        src[k]=approach(w,k,x,marks.get(k))
    for port,k in PORTS.items():
        x=src[k]
        if port=='crouch':
            half=size(x)//2
            x=cat(part(x,slice(half,None)),part(x,slice(1,half+1)))
            x=move(x,-x[0][0]*Z)
        if port=='spin':
            # Preserve the moving derivative. Use the actual loop for each entry and finish.
            for a in x:a[-1]=a[0]
        else:boundary(w,x,x,False,16)
        x=polish(x,w)
        poses[port]=x
        src[k]=x
    shared={**prefix,'atk_dash_compat':('adv_run',0,18)}
    for k,x in src.items():
        a,b=states(k);info=meta[k]=dict(start=a,end=b)
        if k not in PORTS.values():
            if k not in shared:boundary(w,x,poses[a],True,min(29,size(x)//4))
            boundary(w,x,poses[b],False,min(28,size(x)//4))
        if k in shared:
            movement,offset,last=shared[k]
            if 'rise' in k:offset=0
            n=last*4+1
            y=src[movement]
            section=part(y,slice(0,n+24))
            # Translate the rest of the attack by the travel already consumed in the prefix.
            displacement=(section[0][n-1]-x[0][n-1])*Z
            x=src[k]=move(x,displacement)
            sl=slice(n-1,n+24)
            z=part(x,sl);incoming=part(section,sl);u=quint(phase(25))
            st=mix(grips(incoming,w)[:,:,1],grips(z,w)[:,:,1],u)
            after=blendpose(incoming,z,u)
            seat(after,w,st)
            for dst,s,f in zip(x,section,after):
                dst[sl]=f;dst[:n]=s[:n]
            info['entry']=[w.rows[movement]['id'],offset,last]
        if 'jump' in k:info['landing']=dict(push=96,touch=172,absorb=191)
        if k not in PORTS.values():
            start=info['entry'][2]*4 if 'entry' in info else 0
            tail=friction10(part(x,slice(start,None)),action='transfer')
            for dst,v in zip(x,tail):dst[start:]=v
        if k not in PORTS.values():
            start=info['entry'][2]*4 if 'entry' in info else 0
            result=polish(part(x,slice(start,None)),w)
            for dst,v in zip(x,result):dst[start:]=v
        if k in marks:
            marks[k]=int(np.clip(marks[k],9,size(x)-10))
            info['marker']=marks[k]
    return src,meta,marks

def timecuts(w,k,x,hit):
    n=size(x);v=norm(np.gradient(w.tip(x),axis=0))*HZ
    lead=round(np.clip(np.sqrt(w.I/w.brake)*HZ,16,34))
    t=np.arange(n)
    # Use actual velocity on both sides. Keep jumping and rolling entries on the floor.
    base=hit-lead
    if 'jump' in k:base=69
    if 'roll' in k:base=12
    if k.endswith('wind_start'):base=int(.38*n)
    out=hit+lead*.76
    if 'jump' in k:out=max(194,out)
    if k=='atk_whirlwind':out=max(.79*n,out)
    def moving(center,lo,hi):
        center=np.clip(center,lo,hi)
        pick=np.where((t>=lo)&(t<=hi)&(abs(t-center)<10),v-.045*(t-center)**2,-np.inf)
        return int(pick.argmax())
    return moving(base,2,hit-5),moving(out,hit+4,n-4)

def connector(w,x,y,i,j,step):
    a=part(x,i);b=part(y,j)
    turn=R.from_matrix(b[3]@a[3].T).magnitude()
    lift=b[3][1,1]-a[3][1,1]
    torque=w.brake-.38*w.kg*9.81*(w.com-w.hold[0])*lift
    n=round(HZ*np.clip(.37+.46*np.sqrt(3.8*turn*w.I/max(15,torque)),.42,1.09))+1
    t=phase(n);ix=np.arange(n)
    def glide(k):return np.where(k<=1,k,1+5*np.tanh((k-1)/5))
    A=sample7(x,np.minimum(i+glide(ix),size(x)-1))
    shift=(a[0]-b[0])*Z+[0,0,step]
    B=move(sample7(y,np.maximum(0,j-glide(ix[::-1]))),shift)
    if not step:
        # A completed gait has already paid its travel in the player.
        shift=np.zeros(3)
        A=same(part(x,0),n);B=same(part(y,0),n)
    u=quint((t-.025)/.95);waist=quint((t-.045)/.86);weight=quint((t-.09)/.85)
    curve=window(t,.02,.36,.65,.98)
    x0=blendpose(A,B,waist)
    h,q,o,m=x0
    h[:]=mix(A[0],B[0],u)
    pa,pb=points(A),points(B)
    first=9 if pa[0,9,1]>pa[0,32,1] else 32
    # The right and left hands share the same shaft, including grip travel during the lift.
    aa=transpose(A[1][:,4]);bb=transpose(B[1][:,4])
    gripA=grips(A,w)[:,:,1];gripB=grips(B,w)[:,:,1]
    st=mix(gripA,gripB,weight)
    # Shorten the sliding front grip only during the redirection, releasing leverage on pickup.
    if w.family in ('axe','hammer'):st[:,1]-=.32*curve*np.maximum(0,st[:,1]-st[:,0]-.22)
    q[:,4]=blend(A[1][:,4],B[1][:,4],quint((t-.079)/.85))
    m[:]=q[:,4]@blend(aa@A[3],bb@B[3],weight)
    center=lambda a,g,c,p:mul(c,a[2]+g.mean(1)[:,None]*a[3][:,:,1]-p[:,4])
    local=mix(center(A,gripA,aa,pa),center(B,gripB,bb,pb),weight)
    local[:,2]+=.062*curve
    local[:,1]+=(.042+.019*w.I)*curve
    o[:]=points(x0)[:,4]+mul(q[:,4],local)-st.mean(1)[:,None]*m[:,:,1]
    goals=[]
    for foot in feet:
        begin,end=(.15,.406) if foot==first else (.602,.86)
        g=mix(pa[:,foot],pb[:,foot],ramp(t,begin,end))
        base=shoeBase(q,foot)
        g[:,1]=mix(g[:,1],base+.002+.089*bell(t,begin-.035,(begin+end)/2,end+.035),window(t,.018,.11,.89,.982))
        goals.append(g)
    # Move the projected mass toward the receiver before each lift, with a double-support interval.
    g1,g2=goals if first==9 else goals[::-1]
    line=(g1-g2)*Z
    mass=shift_load(x0,w)
    wanted=mix(g2,g1,.33+.34*ramp(t,.411,.562))
    fraction=dot(wanted-mass,line)/np.maximum(.003,dot(line,line))
    shiftBody=limit9(fraction[:,None]*line,.105)*window(t,.02,.144,.78,.978)[:,None]
    shiftBody[:,1]-=.028*curve
    h+=shiftBody;o+=shiftBody
    stepped(x0,goals,window(t,.015,.105,.895,.985))
    protect(x0,w,st,curve)
    seat(x0,w,st,True)
    # Ease the elbow swivel into the solved segment while protecting both shared samples.
    fade=window(t,.014,.17,.83,.986)
    for j,s in HANDS:
        pivot=q[:,j-2:j]
        guide=blend(A[1][:,j-2:j],B[1][:,j-2:j],waist)
        pivot[:]=blend(guide,pivot,fade)
    # Reconstruct after the swivel blend, preventing a disconnected grip during a transfer.
    seat(x0,w,st)
    result=friction10(adjust_floor(x0),action='transfer')
    for v,l,r in zip(result,A,B):
        v[:2]=l[:2];v[-2:]=r[-2:]
    return polish(result,w),shift,first

def bake(stem):
    w=Weapon(stem);src,meta,hits=load_public(w)
    doc=w.doc('B',sha(path(stem,'A')))
    root=doc.doc['asset']['extras']
    graph=root['transitions']={a:{} for a in PORTS}
    combinations=root['combinations']={}
    cuts={k:timecuts(w,k,src[k],h) for k,h in hits.items()}
    for k,x in src.items():w.record(doc,k,x,**meta[k])
    print(stem,'public',len(src),flush=True)
    for a in PORTS:
        for b in PORTS:
            if a==b:graph[a][b]=[]
            elif a=='spin':graph[a][b]=[w.slot('atk_whirlwind_finish'),*graph['low'][b]]
            elif b=='spin':graph[a][b]=[*graph[a]['low'],w.slot('atk_whirlwind_start')]
            elif 'low' in (a,b):
                id='via_'+a+'_'+b
                x,delta,foot=connector(w,src[PORTS[a]],src[PORTS[b]],-1,0,0)
                w.record(doc,id,x,delta=delta,start=a,end=b,label='換勢 · '+a+' → '+b,swingFirst=foot)
                graph[a][b]=[id]
            else:graph[a][b]=['via_'+a+'_low','via_low_'+b]
    for a in hits:
        if states(a)[1]=='spin':continue
        prev=w.slot(a);combinations[prev]={}
        for b in hits:
            if states(b)[0]=='spin':continue
            i,j=cuts[a][1],cuts[b][0]
            dest=w.slot(b);id='link_'+a[4:]+'__'+b[4:]
            x,delta,foot=connector(w,src[a],src[b],i,j,.135 if 'dash' not in b else .19)
            w.record(doc,id,x,delta=delta,combo=True,label=w.rows[a]['label']+' → '+w.rows[b]['label'],
                     attack=prev,target=dest,depart=i,resume=j,swingFirst=foot)
            combinations[prev][dest]=id
        print(stem,a,len(doc.doc['animations']),flush=True)
    w.save(doc,'B')

if __name__=='__main__':bake(sys.argv[1])

