"""Point-first strikes and sagittal cleaves authored over W locomotion."""
from base_x import *
from build_w import capsule_clear
from pose import transport
from wrist import align

def smoothstep(x):
    x=np.clip(x,0,1)
    return x*x*x*(10+x*(-15+6*x))

def columns(direction,thumb,s):
    z=unit(thumb)
    x=s*unit(direction-dot(direction,z)[...,None]*z)
    return np.stack([x,np.cross(z,x),z],-1)

def pivot(s,f):
    return spin(0,s*180*f,0)@np.array([[0.,0,s],[s,0,0],[0,1,0]])

def shoulder_frame(q,j,v,weight):
    # Carry the old roll into the new bend plane without tracking its singularities.
    x=unit(v)*(1 if j<30 else -1)
    original=q[:,j]
    axis=original[:,:,0]
    direction=unit(mix(axis,x,weight))
    guide=aim(axis,direction)@original
    q[:,j]=transport(direction,guide,0)

def orient_hand(q,j,rotation,weight,a):
    # Fix quaternion branch separately on the approach and release.
    x,y=quat(q[:,j]),quat(rotation)
    for region in [np.arange(len(q))<a,np.arange(len(q))>=a]:
        l=np.argmin(np.where(region,abs(weight-.5),2))
        if x[l]@y[l]<0:x[region]*=-1
    old=q[:,j].copy()
    q[:,j]=matrix(mix(x,y,weight))
    q[:,j+1:j+16]=(q[:,j]@transpose(old))[:,None]@q[:,j+1:j+16]

def choreograph(q,p,j,s,goal,pole,hand,weight,a):
    root=p[:,j-2]
    d=unit(goal-root)
    radius=norm(goal-root).clip(.075,.457)
    la,lb=.24,.223
    reach=(radius**2+la**2-lb**2)/(2*radius)
    perp=unit(pole-dot(pole,d)[:,None]*d)
    upper=reach[:,None]*d+np.sqrt(np.maximum(0,la*la-reach**2))[:,None]*perp
    lower=radius[:,None]*d-upper
    for idx,segment in [(j-2,upper),(j-1,lower)]:
        shoulder_frame(q,idx,segment,weight)
    orient_hand(q,j,hand,weight,a)
    temper(q,j)

def thrust(q,p,j,s,c,k,a):
    x=np.arange(len(p))-a
    base=p[:,j-2]
    route=c['route']
    reverse=c['grip']=='reverse'
    down=reverse and ('front' in route or route in ('atk_roll','atk_jump'))
    other=route.endswith(('_l','_left')) and s<0 and len(c['turns'])==1
    jumping='jump' in route
    running='dash' in route
    # The point is already lined up before the wrist drives the weapon.
    if down:
        axis=unit(np.array([-.11*s,-.83,.55]))
        end=np.array([s*.032,.016,.384])
        pole=[s*.55,-.91,-.28]
        knuckles=[-.17*s,.32,.94]
    elif reverse:
        cross=-1 if other else 1
        axis=unit(np.array([-.58*s*cross,-.39,.72]))
        end=np.array([s*(.02 if not other else -.075),-.032,.366])
        pole=[s*.57,-.9,-.35]
        knuckles=[.31*s*cross,.16,.94]
    else:
        axis=unit(np.array([-.055*s,.035,1]))
        end=np.array([s*.012,-.053,.419])
        pole=[s*.76,-.87,-.38]
        knuckles=[-.63*s,.77,.16]
    if jumping and reverse:
        end[1]+=.09
    drive= .335 if reverse else .292
    if jumping or running:drive+=.12
    # Use an absolute weapon lane during penetration, even as the shoulder
    # turns and drops. Project its terminal point onto all reach balls.
    thrust=smoothstep((x+19)/25)
    line=(drive*(thrust-1))[:,None]*axis
    end=base[a+3]+end
    for _ in range(12):
        for i in range(a-15,a+7):
            diff=end+line[i]-base[i]
            end-=diff*max(0,1-.448/max(.0001,norm(diff)))
    chamber=base+end-base[a+3]-axis*min(.26,drive)
    release=base+end-base[a+3]-axis*.205+[s*.075,.025,-.05]
    goal=mix(chamber,end+line,smoothstep((x+34)/19))
    goal=mix(goal,release,smoothstep((x-6)/24))
    # Slight roll back into the outside guard after withdrawal.
    engage=smoothstep((x+45)/28)*(1-smoothstep((x-13)/26))
    free=columns(np.array([s*.17,.08,.98]),np.array([-s*.28,.91,-.31]),s)
    striking=columns(np.array(knuckles),axis*(-1 if reverse else 1),s)
    hand=blend(np.broadcast_to(free,q[:,j].shape),striking,engage)
    pole=np.broadcast_to(pole,base.shape)
    weight=smoothstep((x+min(67,a))/32)*(1-smoothstep((x-27)/max(16,min(35,len(p)-a-28))))
    choreograph(q,p,j,s,goal,pole,hand,weight,a)

def cleave(q,p,j,s,a):
    x=np.arange(len(q))-a
    base=p[:,j-2]
    # Arm starts down before the long blade catches up. Arrest the edge
    # below the target, then let the elbow fold for recovery.
    arm=98-123*smoothstep((x+32)/43)+19*smoothstep((x-11)/30)
    blade=124-151*smoothstep((x+25)/40)+42*smoothstep((x-15)/31)
    arm=np.deg2rad(arm);blade=np.deg2rad(blade)
    ext=.294+.142*smoothstep((x+30)/25)-.125*smoothstep((x-7)/32)
    goal=base+col(-.048+.04*smoothstep((x+32)/32),ext*np.sin(arm),ext*np.cos(arm))
    lane=base[a,0]-.024
    goal[:,0]=mix(goal[:,0],lane,smoothstep((x+28)/19)*(1-smoothstep((x-9)/24)))
    pole=col(-1.,-.44*np.cos(arm),.44*np.sin(arm))
    axis=col(0,np.sin(blade),np.cos(blade))
    knuckles=col(.4,-np.cos(blade),np.sin(blade))
    hand=columns(knuckles,axis,s)
    weight=smoothstep((x+62)/29)*(1-smoothstep((x-23)/38))
    choreograph(q,p,j,s,goal,pole,hand,weight,a)

def stroke(stem,slot):
    t,p,q,it,c=get('B',name(stem,'W'),slot)
    h=p[:,1].copy()
    e=c['event'];route=c['route']
    cut=stem in STEMS[2:4] and route in ('atk_front','atk_roll','atk_jump')
    changed=False
    for k,v in it.items():
        if not v[0,7] or 'shield' in k:continue
        s=side(k);j=14 if s==1 else 37
        rel=transpose(q[:,j])@matrix(v[:,3:7])
        if cut:
            cleave(q,p,j,s,e['tick']);changed=True
        if dagger(k) and slot in ('idle','adv_watch'):
            z=np.linspace(0,2*np.pi,len(t))
            thumb=col(-s*(.4+.05*np.sin(z)),.87,.21+.115*np.cos(z))
            ready=columns(col(-.22*s,-.17,.94),thumb,s)
            orient_hand(q,j,ready,np.ones(len(t)),len(t)//2)
        if stem=='dual' and c['grip']:
            # Prepare the other blade outside the active lane. Set the arm
            # independently of the old swing before laying in either thrust.
            times=np.arange(len(p))
            a=e['tick'];b=max(e['accents'].values())
            w=smoothstep((times-a+63)/35)*(1-smoothstep((times-b-22)/43))
            ready=p[:,j-2]+col(s*.212,-.035+.054*np.sin((times-a)/21),.252)
            hand=columns(np.array([-.26*s,.26,.9]),np.array([-.49*s,.82,-.29]),s)
            choreograph(q,p,j,s,ready,np.broadcast_to([s*.73,-1.,-.36],ready.shape),np.broadcast_to(hand,q[:,j].shape),w,a)
        if k in e.get('accents',{}):
            thrust(q,p,j,s,c,k,e['accents'][k]);changed=True
        if dagger(k) and (c['grip'] or slot in ('idle','adv_watch')):
            # Keep a loose reverse carry outside a forward strike. During a
            # same-grip combination there is no flourish between the hits.
            f=np.ones(len(t))
            if c['grip']=='forward' and k in e['accents']:
                x=np.arange(len(t))-e['accents'][k]
                f=1-smoothstep((x+61)/29)*(1-smoothstep((x-25)/34))
            if 'roll' in route or 'dash' in route or 'jump' in route:
                entry=e['tick']-(70 if 'roll' in route else 59)
                if c['grip']=='forward' and k in e['accents']:
                    f[:e['tick']]=0
                else:f*=smoothstep((np.arange(len(t))-entry)/33)
            if c['grip']:
                # Settle the blade outside the wrist before the last key.
                # Pass into the same loose carry as watch, avoiding a late reflip.
                z=np.arange(len(t))
                release=smoothstep((z-(len(t)-42))/37)
                if f[0]>.99:release+=1-smoothstep(z/32)
                ready=columns(np.array([-.22*s,-.17,.94]),np.array([-s*.44,.87,.315]),s)
                orient_hand(q,j,np.broadcast_to(ready,q[:,j].shape),release,len(t)//2)
            c['turns'][k]=f.tolist()
            digits_w(q,j,s,f)
            rel=pivot(s,f)
            changed=True
        if stem=='dual' and not c['grip'] and e:
            z=np.arange(len(t))
            # Retain the strike and the loop endpoints. Adjust only free travel.
            weight=smoothstep(np.minimum(z,z[-1]-z)/15)
            weight*=smoothstep((abs(z-e['tick'])-2)/13)
            if align(q,j,weight):changed=True
        if changed:
            # Condition fast changes in the IK bend plane away from contact.
            if cut or c['grip']:
                z=np.arange(len(t))
                gate=smoothstep((np.minimum(z,z[-1]-z)-1)/9)
                for beat in (e.get('accents') or {k:e['tick']}).values():
                    gate*=smoothstep((abs(z-beat)-14)/10)
                for m in [j-2,j-1,j]:
                    old=q[:,m].copy()
                    frame=quat(old)
                    q[:,m]=matrix(mix(frame,gauss(frame,3.8 if cut else 2.8,axis=0),gate))
                    if m==j:q[:,j+1:j+16]=(q[:,j]@transpose(old))[:,None]@q[:,j+1:j+16]
            if 'sword' in k and (cut or c['grip']):
                # Give the raised guard room to pass outside the temple.
                w=peak(np.arange(len(t))-e['tick'],-63,-45,-22)
                q[:,j-2:j+16]=spin(0,-13*w,17*w)[:,None]@q[:,j-2:j+16]
            v[:,:3]=fk(q,h)[:,j]+mul(q[:,j],seat(s,k))
            v[:,3:7]=quat(q[:,j]@rel)
    if changed:
        if stem=='dual' and c['grip']:
            gate=np.ones(len(t))
            for key,a in e['accents'].items():
                if side(key)>0:gate*=smoothstep((abs(np.arange(len(t))-a)-14)/12)
            if slot=='atk_melee_sweep_r':
                # Near the entry only. Do not disturb the left second hit.
                stop=82
                capsule_clear(q[:stop],fk(q,h)[:stop],{k:v[:stop] for k,v in it.items()},gate[:stop])
            else:capsule_clear(q,fk(q,h),it,gate)
        else:capsule_clear(q,fk(q,h),it,np.sin(np.linspace(0,np.pi,len(q)))**2)
    if e:
        k=e['key'];v=it[k];tip=v[:,:3]+length(k)*matrix(v[:,3:7])[:,:,1]
        e.update(base=v[:,:3].tolist(),trajectory=tip.tolist(),reach=float(tip[e['tick'],2]))
    c.update(note=c['id']+' · W → X',stroke='cut' if cut else c['grip'])
    return t,h,q,it,c
