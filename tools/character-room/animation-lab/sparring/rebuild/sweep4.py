"""R4 transfers the pinned R3 cut to a coordinated pelvis, spine, shoulder and arm solve."""
from sweep3 import *

SLOT4='sword_2h_r4'
DEST4=OUT/'B'/(SLOT4+'.glb')
R3='f65ecf83bba645ab530f857012e61cf61b20fc46523022b676d4ea3a63c3ef96'

def section(a,b):
    return np.degrees(np.arccos(np.clip(dot(unit(a),unit(b)),-1,1)))

def basis(x,y):
    x=unit(x)
    z=unit(np.cross(x,y))
    return np.stack([x,np.cross(z,x),z],axis=2)

def coordinated(left=12.,right=100.,tilt=27.,*,rear_lock=False,offset=palm_offset,wrap=None):
    assert sha(DEST)==R3
    t,p0,r,it,e0,_=remake()
    _,read_p,read_q,_,_=get('B',SLOT3,'attack')
    assert np.max(abs(read_p-p0))<1.e-6 and np.max(abs(read_q-r))<1.e-6
    key=next(iter(it))
    item=it[key]
    initial=item[:,:3]
    blade=matrix(item[:,3:7])
    x=t*30
    def arc(a,b,c):return smooth_peak(x,a,b,c)
    pivot=arc(5,18,32)
    load=arc(9,26,35)
    lead=arc(23,32.5,39)
    drive=arc(26,35,43)
    catch=arc(34,42,54)
    settle=arc(45,53,62)
    q=r.copy()
    # Reduce excessive separation in the wind-up, retaining the hip lead.
    lag=turn(r[:,4,:,2])-turn(r[:,1,:,2])
    release=lowpass(np.maximum(lag-48,0),5)
    hips=.72*release-4*arc(25,31,36)+5*catch
    chest=-.28*release-6*arc(27,34,39)+3*catch
    # Move the trunk velocity crest ahead of the blade without changing the crossing time.
    source_yaw=turn(r[:,4,:,2])
    lead_curve=np.interp(x+1.25*arc(27,34,42),x,source_yaw)-source_yaw
    chest+=.71*lead_curve+8.5*arc(27,35,42)
    for j,weight in [(1,0),(2,.32),(3,.67),(4,1),(5,.57),(6,.12)]:
        yaw=hips*(1-weight)+chest*weight if j<=4 else weight*chest
        lean=weight*(4*pivot-2*load+8*drive+5*catch-2*settle)
        bank=weight*(-4*load+4*lead+3*catch)
        q[:,j]=spin(0,yaw,0)@r[:,j]@spin(lean,0,bank)
    hip=p0[:,1]+col(-.057*pivot+.016*lead+.022*drive,-.018*pivot-.012*lead+.005*catch,
                     -.025*pivot+.012*drive-.014*catch)
    feet=p0[:,[9,32]].copy()
    # Stabilize the weight-bearing ankle while the free foot travels around it.
    plant=window(x,9,13,27,31)
    feet[:,1,0]+=(p0[72,32,0]-feet[:,1,0])*plant
    feet[:,1,2]+=(p0[72,32,2]-feet[:,1,2])*plant
    # Seat the advancing shoe as it takes weight. Preserve the lifted approach.
    sole=np.full(len(t),10.)
    for j in [9,10]:
        v=BODY['POSITION'][BODY['JOINTS_0'][:,0]==j]-POS[j]
        sole=np.minimum(sole,feet[:,0,1]+p0[:,j,1]-p0[:,9,1]+(q[:,j,1]@v.T).min(1))
    contact=window(x,31,33.5,46,50)
    feet[:,0,1]+=(.0015-sole)*contact
    feet[:,0,0]+=(p0[144,9,0]-feet[:,0,0])*contact
    feet[:,0,2]+=(p0[144,9,2]-feet[:,0,2])*contact
    for j,k in [(7,0),(30,1)]:
        base=hip+mul(q[:,1],POS[j]-POS[1])
        diff=feet[:,k]-base
        hip[:,1]-=np.maximum(0,-diff[:,1]-np.sqrt(np.maximum(.04,.709**2-norm(diff[:,[0,2]])**2)))
    for j,k in [(7,0),(30,1)]:
        base=hip+mul(q[:,1],POS[j]-POS[1])
        hint=p0[:,j+1]+.52*(base-p0[:,j])
        solve(q,j,base,feet[:,k],hint)
    hip[:,1]+=.0015-floor(q,fk(q,hip))
    # Chest-led shoulder glide. Track the leading arm as it extends, then let the rear shoulder absorb.
    c=q[:,4]
    for j,s in [(11,1),(34,-1)]:
        reach=(8*load+11*catch+14*drive if s==1 else -6*load+9*lead+6*drive-4*catch)
        elevation=(6*load+6*drive-3*catch if s==1 else 10*load+4*lead-6*catch)
        q[:,j]=c@spin(0,-s*(15+reach),s*(-5+elevation))
    p=fk(q,hip)
    local=mul(r[:,4].transpose(0,2,1),initial-.5*(p0[:,12]+p0[:,35]))
    local+=col(.023*load+.015*lead-.029*catch+.011*drive,.042*load+.02*drive-.009*catch,
               -.008*load+.017*drive+.002*catch-.014*settle)
    # Move both hands away together as the left upper arm lowers past the chest.
    local+=col(.047,0.,.034)*arc(38,48,57)[:,None]
    origin=.5*(p[:,12]+p[:,35])+mul(c,local)
    # Preserve the R3 sword orbit, with inertial delay into the power phase.
    yaw=turn(blade[:,:,1])+4*load+3*lead-5*catch
    pitch=np.degrees(np.arcsin(blade[:,1,1]))+3*load+1*catch
    if rear_lock:
        # Open the low guard to make space for a fixed rear hand during recovery.
        ready=1-window(x,8,18,46,56)
        yaw+=17*ready-8*window(x,11,23,30,35)
        pitch+=18*ready+3*load
    axis=ray(yaw,pitch)
    side=unit(np.cross([0,1,0],axis))
    up=np.cross(axis,side)
    # Recompute edge, hands, and feasible reach together until the hilt settles.
    for step in range(6):
        tip=origin+1.496625*axis
        tangent=np.gradient(tip,t,axis=0)
        roll=np.arctan2(dot(tangent,up),-dot(tangent,side))
        band=(x>=29)&(x<=39)
        roll=lowpass(np.interp(x,x[band],roll[band]),1.6)*window(x,12,30,38,52)
        edge=-np.cos(roll[:,None])*side+np.sin(roll[:,None])*up
        sword=np.stack([np.cross(axis,edge),axis,edge],axis=2)
        arms=[]
        for j,s,station,deg in [(14,1,STATIONS[0],left),(37,-1,STATIONS[1],right)]:
            # Palm frames follow both the actual edge and the handle, with limited forearm roll.
            if s==-1:
                roll_delta=6*load+6*lead-6*catch
                inclination=6+20*arc(23,32,38)
            elif rear_lock:
                roll_delta=np.zeros_like(t)
                inclination=-tilt
            else:
                roll_delta=-19*load-18*arc(24,32.5,38.5)+46*arc(33,40.5,53)+20*arc(40,48,57)
                inclination=-tilt-2*lead-4*catch-arc(39,48,55)
            a=np.deg2rad(deg+roll_delta)[:,None]
            finger=-s*(np.cos(a)*sword[:,:,0]+np.sin(a)*edge)
            wrist=basis(finger,np.cross(axis,finger))@spin(0,inclination,0)
            delta=station*axis-offset(wrist,s)
            arms.append((j,s,wrist,delta))
        prev=origin.copy()
        for _ in range(6):
            for j,s,wrist,delta in arms:
                vec=origin+delta-p[:,j-2]
                origin-=unit(vec)*np.maximum(0,norm(vec)-.452)[:,None]
        if np.max(norm(prev-origin))<.000001:break
    assert np.max(norm(prev-origin))<.00001
    for j,s,wrist,delta in arms:
        base=p[:,j-2]
        sideway=.29+.12*load-.165*drive+.09*catch if s==1 else .32+.13*load+.025*lead-.09*drive+.11*catch
        if s==1:sideway+=.14*(1-window(x,15,23,36,44))
        else:sideway+=.12*(1-window(x,14,22,40,53))+.37*arc(3,10,17)
        height=-.40+.15*load+.08*drive-.04*catch if s==1 else -.38+.18*load-.07*drive-.08*catch
        pole=col(s*sideway,height,-.135+.055*lead)
        if rear_lock and s==1:
            # Guide the elbow around the pommel, not through the handle.
            pole+=col(.30+1.02*arc(29,37,48)+.50*arc(23,30,35),.145+.045*arc(29,37,46),.19)
        hint=mul(c,pole)
        goal=origin+delta
        actual=solve(q,j-2,base,goal,base+hint)
        assert norm(goal-actual).max()<1.e-5
        pose=fk(q,hip)
        upper=unit(pose[:,j-1]-base)
        lower=unit(goal-pose[:,j-1])
        # The elbow plane sets humerus roll. Transport pronation from the actual palm.
        y=s*unit(np.cross(lower,upper))
        q[:,j-2]=basis(s*upper,y)
        neutral=basis(s*lower,y)
        palm=aim(wrist[:,:,0]*s,lower)@wrist
        # Share axial roll along both bones, without a branch cut at a half-turn.
        angle=np.unwrap(np.arctan2(dot(s*lower,np.cross(y,palm[:,:,1])),dot(y,palm[:,:,1])))
        roll=angle+window(x,0,5,59,63)*(lowpass(angle,2.8)-angle)
        q[:,j-1]=R.from_rotvec((s*roll)[:,None]*lower).as_matrix()@neutral
        q[:,j-2]=R.from_rotvec((s*.19*(roll-roll[0]))[:,None]*upper).as_matrix()@q[:,j-2]
        if wrap:wrap(q,j,s,wrist,axis)
        else:fingers(q,j,s,wrist)
    p=fk(q,hip)
    err=max(norm(p[:,j]+offset(q[:,j],s)-origin-station*axis).max()
            for j,s,station in [(14,1,STATIONS[0]),(37,-1,STATIONS[1])])
    assert err<.00001
    tip=origin+1.496625*axis
    items={};emit(items,key,origin,sword)
    k=np.argmax(np.where((x>31)&(x<39),tip[:,2]-abs(tip[:,0]),-10))
    event=dict(mode='melee',key=key,tick=int(k),at=float(t[k]),times=t.tolist(),reach=float(tip[k,2]),
               trajectory=tip.tolist(),base=(origin+.225*axis).tolist())
    return t,p,q,items,event,err

def bake4():
    bake_sweep(coordinated(),4,DEST4,'828C 轉身橫斬 · R4 全身協調與持劍',motionParent=R3)

if __name__=='__main__':bake4()

