"""B changes the actual posture and load paths. The input is the signed A bank read back from binary."""
from mount import *
from readback import get
guide=json.loads((HERE/'direction.json').read_bytes())
def approved():
    approved=json.loads((OUT/'A-check.json').read_bytes())
    assert len(approved['rows'])==360 and approved['sha256']==sha(OUT/'A/manifest.json')==guide['A']
    for a,pin in zip(actors,approved['files'],strict=True):
        assert sha(OUT/'A'/(a['stem']+'.glb'))==pin

def edited(i,role):
    stem=actors[i]['stem'];f=families[i]
    t,p,q,items,meta=get('A',stem,role)
    u=t/t[-1]
    recipe=guide['controls'][f]
    mass,amplitude,sink=recipe
    if f=='pistols':
        amplitude+=2*((i-26)//2);sink+=.003*((i-26)//2)
    if f=='bow':sink+=.005*(i-15);amplitude+=1.6*(i-15)
    a=np.clip((u-.3)/.7,0,1) if role=='follow' else u
    h=p[:,1].copy();z=0*u
    handed=-1 if f=='pistols' and i%2==0 or f=='fist' and role=='follow' else 1
    if role in ('attack','follow'):
        # Counterturn the pelvis first. Shoulder and head follow on distinct clocks.
        load=peak(a,.014,.27,.485)
        drive=peak(a,.30,.513,.913);brake=peak(a,.529,.672,.968)
        recoil=peak(a,.532,.603,.878) if f in ranged else z
        yaw=handed*amplitude*(load-.57*drive-.38*brake)
        incline=5.2*drive-3.8*load-3.2*mass*recoil+2.7*brake
        bank=-handed*(3.2*load-4.4*drive)
        down=sink*(.75*load+drive+.21*brake)
        surge=.052*drive-.046*load-.055*recoil
        sway=handed*(.036*drive-.043*load+.011*brake)
        if f in ranged:
            incline+=mass*2.4*drive
            yaw*=.76
        speed=1+.19*mass*load-.31*np.exp(-((a-.532)/.098)**2)+.11*mass*brake
        # The reference intervals are for timing and readable poses only.
        # Keep the chain hand low on the load, then recover through the far hip.
        if f=='chain':
            pull=peak(a,.712,.84,.981)
            yaw+=-19*pull+11*load
            down+=.054*load+.027*pull
            surge+=.048*drive-.067*pull
            speed+=.36*load+.54*pull
        elif f=='boom':
            receive=peak(a,.73,.897,1)
            yaw+=17*load-12*brake+9*receive
            bank+=7*load-5*receive
            surge+=.026*receive
            speed+=.27*load+.39*receive
        elif f in ('shotgun','scatter','lmg','sniper','marksman'):
            # Anticipate the lift, lean in at release, and soften the knees on exit.
            incline+=3.8*peak(a,.195,.48,.58)
            down+=.030*peak(a,.55,.806,.98)
        elif f=='harpoon':
            pull=peak(a,.677,.813,.955)
            incline-=7.4*pull
            yaw+=10.5*pull
            surge-=.071*pull
            down+=.044*pull
        if role=='follow':
            down+=.022*peak(u,.03,.22,.43)
            sway+=.029*np.sin(4*np.pi*u/.435)*(1-ramp(u,.29,.43))
    elif role in ('guard','block','parry','hit'):
        protect=ramp(u,.02,.28)*(1-ramp(u,.75,.99))
        load=peak(u,.255,.445,.69) if role!='guard' else z
        drive=peak(u,.465,.63,.87) if role!='guard' else z
        turn={'block':-.62,'guard':.26,'parry':1.35,'hit':-1.19}[role]
        yaw=handed*amplitude*(.43*protect+turn*load-.56*drive)
        incline=3.7*protect-(7.2 if role=='hit' else 4.6)*load+3.1*drive
        bank=handed*(2.6*protect-4*turn*load)
        down=sink*(.73*protect+.75*mass*load-.22*drive)
        surge=.012*protect-.068*load+.021*drive
        sway=handed*(.017*protect+.044*turn*load-.025*drive)
        speed=1-.20*load+.12*drive
    elif role=='evade':
        load=peak(u,.01,.161,.355);air=peak(u,.19,.455,.702);land=peak(u,.56,.76,.977)
        yaw=handed*amplitude*(.8*load-.91*air+.28*land)
        incline=6.1*load-6.2*air+7.4*land
        bank=handed*(-5.5*air+3*land)
        down=sink*(.86*load+.31*air+1.1*land)
        surge=.021*load-.033*air+.039*land
        sway=handed*(-.056*load+.069*air-.02*land)
        speed=1+.14*load-.21*air+.115*land
    else:
        stride=role=='run';s=np.sin(2*np.pi*u)
        yaw=(.4 if stride else .25)*amplitude*s
        incline=(4 if stride else 1.85)+.83*s
        bank=2.2*s
        down=.009*(1-np.cos(np.pi*2*u))
        surge=.006*s;sway=.013*s;speed=1+z
    h+=col(sway,-down,surge)
    for j,amount in [(1,.55),(2,.7),(3,.88),(4,1),(11,1),(34,1),(5,.63),(6,.24)]:
        lag=-1 if j==1 else 1 if j in (4,11,34) else 0
        y=np.roll(yaw,lag)
        q[:,j]=spin(incline*amount,y*amount,bank*amount)@q[:,j]
    if f=='great' and role=='attack':
        # Allow the rear shoulder to travel with the long grip. Without this,
        # the forward wrist competes with an overfolded support elbow.
        reach=peak(a,.275,.54,.80)
        for j in (3,4,11,34):q[:,j]=blend(q[:,j],spin(13+4*reach,6,0),.74*reach)
    # Preserve floor contacts. Change stance during the step, never along a planted sole.
    if role!='run':
        for j,s in [(7,1),(30,-1)]:
            goal=p[:,j+2].copy()
            if role=='evade':
                goal[:,0]+=handed*.124*ramp(u,.536,.824) if s==1 else handed*.124*ramp(u,.37,.65)
            if role in ('attack','follow') and s==1:
                push=ramp(a,.209,.49)*(1-ramp(a,.747,.98))
                goal[:,0]+=handed*.034*push;goal[:,2]+=.051*push
            base=h+mul(q[:,1],POS[j]-POS[1])
            limit=np.sqrt(np.maximum(.102,.705**2-((goal-base)[:,[0,2]]**2).sum(1)))
            h[:,1]-=np.maximum(0,base[:,1]-goal[:,1]-limit)
            if s==1:feet=[goal]
            else:feet.append(goal)
        for (j,s),goal in zip([(7,1),(30,-1)],feet):
            base=h+mul(q[:,1],POS[j]-POS[1])
            pole=p[:,j+1]+[s*.047,0,.277]
            solve(q,j,base,goal,pole)
    h[:,1]+=np.maximum(.0015-floor(q,fk(q,h)),0)
    mounted,err,k,mode,at,tip,base=project(i,role,u,q,h,a,recipe)
    p=fk(q,h)
    times=np.r_[0,np.cumsum(np.diff(t)*(speed[1:]+speed[:-1])/2)]
    times*=t[-1]/times[-1]
    e={}
    if role in ('attack','follow'):
        at=.3+.7*at if role=='follow' else at
        ix=np.argmax(tip[:,2]-.25*np.abs(tip[:,0])) if mode=='throw' else round(at*(len(t)-1))
        e=dict(mode=mode,key=k,tick=int(ix),trajectory=tip,base=base if base is not None else tip)
    return times,p,q,mounted,e,float(err)

