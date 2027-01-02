from motion import *

def stance(i,role,u):
    f=families[i]
    q,root,a=body_input(i,role,u)
    n=len(u);eye=np.broadcast_to(np.eye(3),(n,3,3))
    action=role in ('attack','follow');attack=a if action else u
    load=peak(a,.03,.30,.54) if action else 0*u
    hit=peak(a,.28,.54,.97) if action else 0*u
    catch=peak(u,.16,.45,.82) if role in ('parry','block','hit') else 0*u
    two=f in heavy
    # Retain the donor trunk and counter-turn. Limit yaw on the smaller target for weapon clearance.
    for j in [1,2,3,4,5,6,11,34]:
        w={1:.54,2:.61,3:.67,4:.71,5:.54,6:.42,11:.71,34:.71}[j]
        if role in ('guard','parry','block') and f not in shields:w*=.56
        if f in ranged:w*=.55
        q[:,j]=blend(eye,q[:,j],w)
    roll=peak(u,.08,.40,.87) if role=='evade' else 0*u
    lean=(6 if two else 2)+9*hit+3*load-6*catch+6*roll
    handed=-1 if f=='pistols' and i%2==0 else 1
    extra=handed*(12*load-10*hit)
    if action and f=='fist':extra*=(-1 if role=='follow' else 1)
    for j,w in ((2,.42),(3,.85),(4,1),(11,1),(34,1),(5,.65),(6,.18)):
        q[:,j]=spin(lean*w,extra*w,0)@q[:,j]
    hip=POS[1]+root*np.array([.40,.64,.46])
    hip[:,1]=.807+np.clip(root[:,1]*.57,-.092,.032)-.03*load-.065*hit-.035*catch-.06*roll
    hip[:,2]=np.clip(hip[:,2],-.06,.085)
    hip[:,0]=np.clip(hip[:,0],-.07,.07)
    trip=.0*u
    if role=='follow':
        stride=.94 if not f in ranged else .75
        trip=stride*ramp(u,0,.40)
    if role=='evade':
        trip=-(1.24 if two else 1.43)*ramp(u,.09,.75)
        hip[:,2]=np.clip(hip[:,2],-.055,0)*(1-ramp(u,.72,1))
    step=.25 if action and f not in ranged else .108 if action else 0
    hip[:,2]+=trip+step*hit-.08*catch-.037*load
    if role!='run':
        for j,s in [(7,1),(30,-1)]:
            lead=s==1
            z=.095*s+u*0
            x=s*(.142+.016*two)+u*0
            lift=u*0
            if action:
                if role=='follow':
                    for phase in ([(.00,.177),(.238,.457)] if lead else [(.093,.289),(.34,.486)]):
                        start,end=phase;z+=stride*.5*ramp(u,start,end);lift+=.124*peak(u,start,(start+end)*.5,end)
                if lead:
                    z+=step*1.29*ramp(a,.205,.505)*(1-ramp(a,.745,.98))
                    lift+=.071*peak(a,.20,.35,.51)+.05*peak(a,.74,.86,.99)
                else:
                    z+=step*.39*peak(a,.38,.6,.91)
                    lift+=.027*peak(a,.36,.59,.91)
            elif role=='evade':
                for start,end in ([(.19,.42),(.53,.83)] if lead else [(.045,.29),(.36,.65)]):
                    z+=trip[-1]*.5*ramp(u,start,end);lift+=.105*peak(u,start,(start+end)*.5,end)
            elif role in ('block','parry','guard'):
                x+=s*.059*peak(u,0,.42,1)
            jnt=hip+mul(q[:,1],POS[j]-POS[1])
            goal=col(x,.140+lift,z)
            # Fit the pelvis height to the reachable leg envelope before solving the two links.
            reach=np.sqrt(np.maximum(.15,.704**2-np.square((goal-jnt)[:,[0,2]]).sum(1)))
            hip[:,1]=np.minimum(hip[:,1],goal[:,1]+reach-(jnt[:,1]-hip[:,1]))
            if lead:feet=[goal]
            else:feet.append(goal)
        hip[:,1]=gaussian_filter1d(hip[:,1],.83,mode='nearest')
        for (j,s),goal in zip([(7,1),(30,-1)],feet):
            base=hip+mul(q[:,1],POS[j]-POS[1])
            pole=base+mul(q[:,j],POS[j+1]-POS[j])+np.array([s*.09,0,.38])
            solve(q,j,base,goal,pole)
            q[:,j+2]=spin(0,8*s+2*np.sin(u*np.pi),0)
            q[:,j+3]=q[:,j+2]
    else:
        hip[:,1]=.81+root[:,1]*.56
        hip[:,2]=root[:,2]*.28
    return q,hip,a,trip

def solve(q,j,base,goal,pole):
    l1,l2=POS[j+1]-POS[j],POS[j+2]-POS[j+1]
    d=unit(goal-base);a=norm(l1);b=norm(l2)
    dist=np.clip(norm(goal-base),abs(a-b)+.035,a+b-.003)
    x=(dist**2+a*a-b*b)/(2*dist)
    v=pole-base
    normal=unit(v-dot(v,d)[:,None]*d)
    mid=base+d*x[:,None]+normal*np.sqrt(np.maximum(0,a*a-x*x))[:,None]
    end=base+d*dist[:,None]
    if j in (12,35):
        s=1 if j==12 else -1
        for ix,dir in [(j,mid-base),(j+1,end-mid)]:
            # Express bend in a transported frame. The donor arm can point opposite the new target.
            bins=unit(dir)*s
            defaults=aim(np.broadcast_to([0,0,1],bins.shape),bins)@spin(0,-90,0)
            q[:,ix]=transport(bins,defaults,0)
    else:
        q[:,j]=aim(mul(q[:,j],l1),mid-base)@q[:,j]
        q[:,j+1]=aim(mul(q[:,j+1],l2),end-mid)@q[:,j+1]
    return end
def floor(q,p):
    y=np.ones(len(q))*5
    for j in [9,10,32,33]:
        v=BODY['POSITION'][BODY['JOINTS_0'][:,0]==j]-POS[j]
        y=np.minimum(y,p[:,j,1]+(q[:,j,1]@v.T).min(1))
    return y
def fingers(q,j,s,hand,openhand=0):
    q[:,j]=hand
    for k in range(5):
        for d in range(3):
            ix=j+1+k*3+d
            if k==0:q[:,ix]=hand@spin(-25,-s*(5-18*d),-s*(23+18*d)*(1-openhand))
            else:
                angle=(58,117,167)[d]+(k-2)*2.5
                q[:,ix]=hand@spin(0,0,-s*angle*(1-openhand))
def transport(direction,proposal,col_index=2):
    # Parallel-transport a continuous frame across the parallel-to-grip singularity.
    turns=aim(direction[:-1],direction[1:])
    m=proposal.copy()
    for j,step in enumerate(turns):m[j+1]=step@m[j]
    idx=(col_index+1)%3
    d=m[:,:,idx];dest=proposal[:,:,idx]
    drift=np.unwrap(np.arctan2(dot(np.cross(d,dest),direction),dot(d,dest)))
    drift=gaussian_filter1d(drift,3.,mode='nearest')
    return R.from_rotvec(direction*drift[:,None]).as_matrix()@m
def grip_frame(s,axis,out):
    # In T pose the palm points down, fingers follow signed X and the thumb edge points forward.
    z=unit(axis)
    x=s*unit(out-dot(out,z)[:,None]*z)
    return transport(z,np.stack([x,np.cross(z,x),z],-1))
def palm_offset(mat,s):return mul(mat,[s*.052,-.026,0])
def station(q,p,j,s,center,mat):
    base=p[:,j-2];d=norm(center-palm_offset(mat,s)-base)
    return d
def bind_hand(q,p,j,s,center,mat,openhand=0):
    base=p[:,j-2]
    wrist=center-palm_offset(mat,s)
    pole=base+np.array([s*.36,-.32,-.12])+.14*(p[:,j-1]-base)
    actual=solve(q,j-2,base,wrist,pole)
    fingers(q,j,s,mat,openhand)
    return actual+palm_offset(mat,s)

