"""R9 stance and weight transfer on the R8 greatsword mannequin."""
from drive8_check import *
from scipy.ndimage import gaussian_filter1d as smooth9
from scipy.sparse import diags,eye
from scipy.sparse.linalg import spsolve

SLOT9='sword_2h_r9'
DEST9=OUT/'B'/(SLOT9+'.glb')
PARENT9='ad8c0c360896f4de2853455bb0eef7fe7b6b1c7e8684026b87295fb9f72b5073'
assert sha(DEST8)==PARENT9
feet=[9,32]
def readpose(k):
    t,p,q,o,m,e=read8(k,False)
    return (p[:,1],q,o,m),e
def shoe(p,q,i):
    return np.concatenate([p[:,k,None]+limbs[k][0]@transpose(q[:,k]) for k in (i,i+1)],1)
def support(x):
    p=points(x);q=x[1]
    vs=[shoe(p,q,i) for i in feet]
    y=np.array([v[:,:,1].min(1) for v in vs]).T
    return p,vs,y
def slips(v,ix=None):
    if ix is None:ix=v[:-1,:,1].argmin(1)
    return np.diff(v,axis=0)[np.arange(len(ix)),ix]*Z
def ranges9(mask):
    return np.flatnonzero(np.diff(np.r_[0,mask,0])).reshape(-1,2)
def metrics(x):
    p,vs,y=support(x)
    d=np.array([norm(slips(v)) for v in vs]).T
    mask=np.maximum(y[:-1],y[1:])<=.012
    m=mask*d
    return np.round(np.r_[m.sum(0),m.max(0),y.min(1).max()]*1000,1)

def diff9(n,j):
    return diags(([-1,1] if j==1 else [1,-2,1]),np.arange(j+1),shape=(n-j,n),format='csr',dtype=float)

def correct9(speed,w,begin,end,damp=.00008):
    # Fit displacement, not a new trajectory per frame. Constrain both incoming and outgoing keys.
    n=len(speed)+1
    d=diff9(n,1);a=diff9(n,2);weight=diags(w)
    mat=eye(n)*damp+d.T@(weight+eye(n-1)*.003)@d+.48*(a.T@a)
    rhs=-(d.T@(speed*w[:,None]))
    result=np.zeros((n,3));result[:2]=begin;result[-2:]=end
    result[2:-2]=spsolve(mat.tocsc()[2:-2,2:-2],(rhs-mat@result)[2:-2])
    return result

def shiftmass(x,p,goals,lean,mask,spread=0.,poleMode=0):
    # Pelvis carries weight first. The spine counter-rotates and the shoulder assembly
    # transports both hands and blade together, without an independent wrist blend.
    h,q,o,m=x
    axis=mul(transpose(q[:,1]),lean)
    roll=axis[:,0]*-42
    pitch=axis[:,2]*30
    q[:,1]=q[:,1]@spin(pitch,0,roll)
    q[:,2]=q[:,2]@spin(pitch*.52,0,roll*.52)
    q[:,3]=q[:,3]@spin(-pitch*.20,0,-roll*.20)
    h+=lean
    pp=fk(q,h)
    o+=pp[:,4]-p[:,4]
    # Lower the pelvis before a supporting knee runs out of extension.
    extra=np.zeros(len(h))
    for i,g in zip(feet,goals):
        j=i-2
        reach=norm(POS[j+1]-POS[j])+norm(POS[j+2]-POS[j+1])-.005
        vertical=np.sqrt(np.maximum(.01,reach**2-norm((g-pp[:,j])*Z)**2))
        extra=np.maximum(extra,pp[:,j,1]-g[:,1]-vertical)
    drop=smooth9(maximum_filter1d(extra,4),1.7)*mask
    drop=np.minimum(drop,np.minimum(.119,np.maximum(0,(W@m[:,1].T+o[:,1]).min(0)-.002)))
    h[:,1]-=drop;o[:,1]-=drop
    pp=fk(q,h)
    for i,s,g in zip(feet,[1,-1],goals):
        j=i-2
        prev=q[:,j:i].copy()
        # Transport the bend plane through near-extension instead of projecting
        # the old knee onto a new axis that can pass right through that knee.
        axis=unit(pp[:,i]-pp[:,j])
        oldKnee=pp[:,j+1]-pp[:,j]
        pole=unit(oldKnee-axis*dot(oldKnee,axis)[:,None])
        pole=pp[:,j]+.195*mul(aim(axis,g-pp[:,j]),pole)+s*q[:,1,:,0]*np.asarray(spread).reshape(-1,1)
        if poleMode&8 or np.ndim(spread)==0:pole=pp[:,j+1]+s*q[:,1,:,0]*np.asarray(spread).reshape(-1,1)
        if poleMode&32:
            pole=pp[:,j]+smooth9(pole-pp[:,j],3,axis=0)
        solve(q,j,pp[:,j],g,pole)
        strength=mask if np.ndim(spread)==0 else np.maximum(mask,quint((.024-g[:,1]+shoeBase(q,i))/.012))
        q[:,j:i]=blend(prev,q[:,j:i],strength)
    return adjust_floor(x)

def mass9(x,p):
    # Approximate the projection of the body and prop, in metres.
    h,q,o,m=x
    return (.47*p[:,1]+.24*p[:,4]+.10*p[:,6]+.055*(p[:,8]+p[:,31])+.04*(p[:,14]+p[:,37]))*(54/(54+mass))+(o+com*m[:,:,1])*(mass/(54+mass))

def limit9(v,cap):
    return v*np.minimum(1,cap/np.maximum(norm(v),1e-8))[:,None]

@lru_cache(None)
def core9(k,amount=1.):
    x=copy7(raw(k));h,q,o,m=x
    p,vs,y=support(x);n=len(h);t=np.arange(n)
    if k=='atk_jump_right':
        # Keep the forefeet from following an airborne yaw before the push-off.
        # Allow ankle roll while delaying yaw until the sole has lifted.
        for i in feet:
            axis=q[:,i,:,2]
            yaw=np.unwrap(np.arctan2(axis[:,0],axis[:,2]))
            turn=(yaw[76]-yaw)*window(t,75,86,96,115)
            q[:,i:i+2]=spin(0,np.rad2deg(turn),0)[:,None]@q[:,i:i+2]
        p,vs,y=support(x)
    spinIn,spinOut=[v=='spin' for v in route(k)]
    weights=quint((.019-np.maximum(y[:-1],y[1:]))/.007)
    if k=='atk_whirlwind':
        # The spinning forefoot still supports the turn during toe roll.
        weights[115:516,0]=1
    if k=='atk_whirlwind_start':weights[116:,0]=1
    velocity=np.stack([slips(v) for v in vs],axis=1)
    correction=[]
    for j in (0,1):
        v=velocity[:,j]
        a,b=np.zeros((2,3)),np.zeros((2,3))
        if spinIn:a[1]=-velocity[0,0]
        if spinOut:b[0]=velocity[-1,0]
        correction.append(correct9(v,weights[:,j],a,b,.000006))
    # The pivot follows the same sole point throughout a complete turn.
    w=weights.copy()
    w=w/(np.maximum(w.sum(1),1)[:,None])
    sp=(velocity*w[:,:,None]).sum(1)
    root=correct9(sp,weights.max(1),a,b,.000017)
    if spinIn or spinOut or k=='atk_whirlwind':
        stop=n if spinOut else (119 if spinIn else 550)
        start=0 if spinIn else 112
        u=quint((t-start+13)/12) if start else np.ones(n)
        if stop<n:u*=quint((stop-t)/20)
        root=mix(root,correction[0],u)
    if k in ('atk_dash','atk_sneak_rise'):
        # Treadmill lead-in. Convert the pre-attack steps to actor travel once.
        stop=92 if k=='atk_dash' else 42
        stride=np.zeros(3);stride[2]=-sp[:stop,2].sum()
        tail=np.repeat(stride[None],2,axis=0)
        root=correct9(sp,weights.max(1),a,tail,.0000001)
        for i in (0,1):
            correction[i]=correct9(velocity[:,i],weights[:,i],a,tail,.0000001)
    if 'whirlwind' in k:
        # Rotate on the left forefoot. Preserve both angular boundary samples.
        pivot=-np.vstack([np.zeros(3),np.cumsum(velocity[:,0],axis=0)])
        if spinIn and spinOut:
            root=pivot-quint(t/(n-1))[:,None]*pivot[-1]
        elif spinIn:
            root=pivot.copy()
            root[-2]=root[-1]
        elif spinOut:
            fixed=pivot-pivot[-1]
            root=mix(root,fixed,quint((t-149)/36))
        else:
            root=mix(root,pivot,quint((t-84)/28))
            root[-2]=root[-1]
        correction[0]=root
        correction[1]=mix(correction[1],root,u if not spinIn else np.ones(n))
    root*=amount
    x=move(x,root)
    mask=quint((t-1)/8)*quint((t[::-1]-1)/8)
    p=points(x)
    loadMask=smooth9(quint((.046-y)/.028),2.2,axis=0)
    if k=='atk_jump_right':loadMask*=(1-window(t,95,105,145,166))[:,None]
    if k=='atk_roll_right':loadMask*=1-window(t,95,119,155,177)[:,None]
    goals=[p[:,i]+limit9(amount*c-root,.155)*(mask*loadMask[:,j])[:,None] for j,(i,c) in enumerate(zip(feet,correction))]
    if k=='atk_whirlwind':
        goals[1]=p[:,32]+(goals[1]-p[:,32])*(1-quint((t-80)/23))[:,None]
    if k=='atk_whirlwind_start':
        goals[1]=p[:,32]+(goals[1]-p[:,32])*(1-quint((t-80)/23))[:,None]
    # Keep a weighted knee over its planted shoe. Do not disturb flight.
    residual=np.mean([g-p[:,i] for g,i in zip(goals,feet)],axis=0)
    lean=limit9(smooth9(residual,4,axis=0)*.45,.036)*mask[:,None]
    if 'whirlwind' in k:mask*=1-quint((t-78)/28) if not spinIn else 0
    if k in ['atk_whirlwind_finish','atk_whirlwind']:
        # Weight arrives on the right after the last rotation. Lock that shoe
        # relative to the moving pelvis during the double-support deceleration.
        begin=94 if spinIn else 558
        mask=quint((t-begin)/(34 if spinIn else 12))*quint((t[::-1]-1)/8)
        goals[0]=p[:,9].copy()
        goals[1]=p[:,32]+limit9(correct9(slips(shoe(p,q,32)),weights[:,1],np.zeros((2,3)),np.zeros((2,3)),.000002),.18)
        lean*=0
    saved=copy7(x)
    result=shiftmass(x,p,goals,lean,mask)
    for a,b in zip(result,saved):a[:2]=b[:2];a[-2:]=b[-2:]
    if k!='atk_whirlwind_loop':
        p,vs,y=support(result)
        w=quint((.022-np.maximum(y[:-1],y[1:]))/.010)
        if 'whirlwind' in k:w[:,0]*=10
        v=sum(slips(v)*w[:,i,None] for i,v in enumerate(vs))/np.maximum(1,w.sum(1))[:,None]
        extra=correct9(v,9*w.max(1),np.zeros((2,3)),np.zeros((2,3)),.000002)
        result=move(result,limit9(extra,.115))
    return result

def check9(x,mid=True):
    h,q,o,m=x;t=np.arange(len(h))/HZ
    def reader(k,dense):
        return sample_glb(t,points(x),q,{key:np.column_stack([o,R.from_matrix(m).as_quat()])},{'id':k,'event':{}},dense)
    r=audit('test',mid,reader)
    return {**r['contacts'],**self_contact('test',mid,reader)}

def shoeBase(q,i):
    toe=mul(q[:,i],POS[i+1]-POS[i])
    return -np.minimum((q[:,i,1]@limbs[i][0].T).min(1),toe[:,1]+(q[:,i+1,1]@limbs[i+1][0].T).min(1))

def bound9(l,r,e,x):
    i=e['depart'];j=e['resume']
    left=core9(l);right=core9(r)
    a=part(left,slice(i,i+2));b=part(right,slice(j-1,j+1))
    shift=np.array(e['delta'])+((a[0][0]-raw(l)[0][i])-(b[0][-1]-raw(r)[0][j]))*Z
    return a,move(b,shift),shift

def join9(l,r,X,e,style=0):
    # Keep each boundary's two samples so both sides inherit the same first difference.
    h,q,o,m=x=copy7(X)
    A,B,shift=bound9(l,r,e,x)
    n=size(x);t=phase(n);k=np.arange(n)
    left=quint(1-(k-1)/(.30*n));right=left[::-1]
    # Transport the full pose by the incoming and outgoing root corrections.
    v=A[0][0]-h[0]
    dv=A[0][1]-h[1]-v
    w=B[0][-1]-h[-1]
    dw=B[0][-2]-h[-2]-w
    def impulse(i):return (i*np.exp(-np.maximum(i-1,0)/4))[:,None]
    offset=mix(broadcast(v,n),broadcast(w,n),quint(t))+dv*impulse(k)+dw*impulse(k[::-1])
    h+=offset;o+=offset
    for end,u,ix in [(A,left,0),(B,right,-1)]:
        for arr,target in [(q,end[1]),(m,end[3])]:
            rot=target[ix]@transpose(arr[ix])
            arr[:]=blend(arr,rot@arr,u)
        o+=u[:,None]*(end[2][ix]-o[ix])
    for old,a,b in zip(x,A,B):
        old[:2]=a;old[-2:]=b
    p=points(x);vs=[shoe(p,q,i) for i in feet]
    y=np.array([v[:,:,1].min(1) for v in vs]).T
    first=int(y[0,0]<y[0,1])
    # Keep the screened order where either foot can legitimately carry the load.
    if max(y[0])<.014:
        first=int(actor(l)[leave(l),9,1]<actor(l)[leave(l),32,1])^(e['variant']&1)
    if style&1:first=1-first
    goals=[];mask=window(t,.008,.079,.920,.992)
    for j,i in enumerate(feet):
        early=j==first
        a,b=(.127,.407) if early else (.587,.853)
        # Heel lifts before the horizontal pass. Landing precedes weight transfer.
        s=quint((t-a)/(b-a))
        lift=window(t,max(0,a-.049),a+.085,b-.082,min(1,b+.045))
        ca=q[1,i:i+2];cb=q[-2,i:i+2]
        sole=blend(broadcast(ca,n),broadcast(cb,n),s)
        q[:,i:i+2]=blend(q[:,i:i+2],sole,window(t,.018,.10,.90,.982))
        goal=mix(broadcast(p[1,i],n),broadcast(p[-2,i],n),s)
        base=shoeBase(q,i)
        # Contact is defined by the sole geometry, not the ankle height.
        toeRise=np.clip(.136*norm((p[-1,i]-p[0,i])*Z),.031,.079)
        gap=mix(np.full(n,y[0,j]),np.full(n,y[-1,j]),s)
        gap=mix(gap,np.full(n,.0016),window(t,.008,.092,.91,.992))
        goal[:,1]=base+gap+toeRise*lift
        if (e['variant']&2) or (style&2):
            goal+=q[:,1,:,0]*(1 if j==0 else -1)*(.095*arc_amount(s))[:,None]*Z
        goals.append(goal)
    # Shift load while both soles are down. The pelvis leads the chest.
    pre=1-first
    transfer=quint((t-.375)/.246)
    # End on the foot actually supporting the next attacking key.
    if y[-1,first]>.014:transfer*=1-quint((t-.857)/.127)
    desired=mix(goals[pre],goals[first],transfer)
    axis=unit((goals[first]-goals[pre])*Z)
    delta=(desired-mass9(x,p))*Z
    drive=limit9(.49*delta+.11*axis*dot(delta,axis)[:,None],.087 if not style&4 else .046)
    lean=smooth9(drive,2.15,axis=0)*window(t,.011,.21,.77,.989)[:,None]
    spread=(.184 if style&64 else .132 if style&16 else .077 if (e['variant']&2 or style&2) else .015)*arc_amount(t)
    # Resolve the horizontal balance across the actual two shoe positions.
    # Bias the correction over the entire loading phase, not only at the release key.
    original=copy7(x)
    result=shiftmass(x,p,goals,lean,mask,spread,style)
    for attempt in range(2):
        body=points(result)
        line=(body[:,feet[first]]-body[:,feet[pre]])*Z
        frac=dot(mass9(result,body)-body[:,feet[pre]],line)/np.maximum(.002,dot(line,line))
        receiving=(t>=.54)&(t<=.57)
        departing=(t>=.38)&(t<=.425)
        lag=max(.567-frac[receiving].mean(),0)
        early=max(frac[departing].mean()-.452,0)
        if max(lag,early)<.016:break
        gain=quint((t-.357)/.25)
        change=lag*gain-early*(1-gain)
        change=limit9(change[:,None]*line,.256)
        lean=lean+smooth9(change,1.65,axis=0)*window(t,.026,.311,.643,.966)[:,None]
        result=shiftmass(copy7(original),p,goals,lean,mask,spread,style)
    for old,a,b in zip(result,A,B):
        old[:2]=a;old[-2:]=b
    return result,shift,first

def choose9(l,r,x,e):
    # Try the opposite support order when the free boot would cross the stance leg.
    attempts=[0,1,2,3,4,5,6,7,32,33,56,57,72,73,104,105,9,8,25,24,12,13,28,29,34,35]
    if (l,r)==('atk_whirlwind_finish','atk_sweep_l'):attempts.insert(0,57)
    old,vs,heights=support(x)
    initial=int(heights[0,0]<heights[0,1])
    order=int(actor(l)[leave(l),9,1]<actor(l)[leave(l),32,1])^(e['variant']&1)
    toggle=(initial^order) if max(heights[0])>=.014 else 0
    attempts=[s^toggle for s in attempts if s%2==0]+[s^toggle for s in attempts if s%2]
    if (l,r)==('atk_whirlwind_finish','atk_sweep_l'):attempts.insert(0,57)
    frozen=np.maximum(heights[1:],heights[:-1])<.012
    ceiling=sum(sum(norm(slips(v))*frozen[:,i]) for i,v in enumerate(vs))
    reserve=None
    for style in dict.fromkeys(attempts):
        z,delta,first=join9(l,r,x,e,style)
        m=scan8(z)
        if m[5]<0 or m[6]>18 or m[3]>1.5 or m[4]>90 or metrics(z)[-1]>13:continue
        p,shoes,y=support(z);t=phase(len(p))
        span=(p[:,feet[first]]-p[:,feet[1-first]])*Z
        projected=dot(mass9(z,p)-p[:,feet[1-first]],span)/np.maximum(.002,dot(span,span))
        if not (projected[(t>=.38)&(t<=.425)].mean()<.5<projected[(t>=.54)&(t<=.57)].mean()):continue
        lost=sum(sum(norm(slips(v,vs[i][:-1,:,1].argmin(1)))*frozen[:,i]) for i,v in enumerate(shoes))
        if lost>ceiling and reserve is not None:continue
        if check9(z):continue
        if lost<=ceiling:return z,delta,first,style
        reserve=z,delta,first,style
    if reserve:return reserve
    raise ValueError('Unsafe path '+l+' / '+r)
def bake9():
    d=load(DEST8)
    doc=Asset();doc.add_prop(dict(key=key,name='Kit499sword'))
    doc.doc['asset']=copy.deepcopy(d['asset'])
    doc.doc['asset']['extras'].update(motionParent=PARENT9,revision=9)
    lookup={role(k):k for k in atks}
    for a in d['animations']:
        k=a['name'];e=copy.deepcopy(a['extras'])
        x,_=readpose(k)
        if e.get('combo'):
            l,r=lookup[e['attack']],lookup[e['target']]
            x,delta,first,style=choose9(l,r,x,e)
            e.update(delta=delta.tolist(),travel=float(delta[2]),swingFirst=feet[first],stancePath=style,revision=9)
            if r==entries[-1]:print('Transferred',l,flush=True)
        elif k in lookup:
            x=core9(lookup[k])
            delta=(x[0][-1]-x[0][0])*Z
            e.update(delta=delta.tolist(),travel=float(delta[2]),revision=9)
            track=tip(x);j=e['event']['tick']
            e['event'].update(trajectory=track.tolist(),base=(x[2]+.225*x[3][:,:,1]).tolist(),reach=float(track[j,2]))
        h,q,o,m=x;e['hips']=h.tolist()
        items={};emit(items,key,o,m)
        doc.take(k,np.arange(len(h))/HZ,(points(x),q),items,e)
    tmp=DEST9.with_suffix('.partial');doc.save(tmp);tmp.replace(DEST9)
    print('Exported',DEST9.name,sha(DEST9),len(doc.doc['animations']),flush=True)
if __name__=='__main__':bake9()

