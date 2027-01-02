"""Greatsword revision 2. One retargeted attack. Keep entry and exit grips identical to the equipped idle."""
from mount import *
from readback import get,filedata
from scipy.interpolate import CubicSpline
import copy
STEM='sword_2h'
KEY='Melee_2H_Attack_Slice'
SLOT='sword_2h_r2'
WORK=OUT/'greatsword'
WORK.mkdir(exist_ok=True)
CONTROL={'A':'592c96ad10dd','B':'09a3ca10fbb4'}
STATIONS=(-.066,.042)
def rest(ver):
    t,p,q,it,meta=get(ver,STEM,'idle')
    baseline=q.copy()
    item=next(iter(it.values()))
    handle=matrix(item[:,3:7])[:,:,1]
    for j,side,station in zip((14,37),(1,-1),STATIONS):
        base=p[:,j-2]
        wrist=item[:,:3]+handle*station-palm_offset(q[:,j],side)
        solve(q,j-2,base,wrist,p[:,j-1])
        adjusted=fk(q,p[:,1])
        for b in [j-2,j-1]:
            source=unit(p[:,b+1]-p[:,b])
            updated=unit(adjusted[:,b+1]-adjusted[:,b])
            q[:,b]=aim(source,updated)@baseline[:,b]
    return t,fk(q,p[:,1]),q,it,meta

def start(ver):
    path=OUT/ver/(STEM+'.glb')
    assert sha(path).startswith(CONTROL[ver])
    t,p,q,it,_=rest(ver)
    k=next(iter(it));obj=it[k][0]
    return p[0],q[0],k,obj[:3],matrix(obj[3:7])

def lowpass(x,sigma):
    return gaussian_filter1d(x,sigma,axis=0,mode='nearest')
def curve(x,y,u):
    return PchipInterpolator(x,y)(u)
def quint(x):
    x=np.clip(x,0,1)
    return x*x*x*(10+x*(-15+6*x))
def window(x,a,b,c,d):
    return quint((x-a)/(b-a))*quint((d-x)/(d-c))
def smooth_peak(u,a,b,c):
    return window(u,a,b,b,c)
def turn(vec):
    return np.degrees(np.unwrap(np.arctan2(vec[:,0],vec[:,2])))

def transfer_sweep():
    p0,q0,_,o0,m0=start('A')
    n=127
    t=np.linspace(0,1.96,n);u=t/t[-1]
    # Read the actual moving hand stations in the pack. Mirror the body together
    # with the feet and the elbow hints, so the leading hand is the right hand.
    ticks=[0,4,7.5,8,9,10,11,13,18,21,24,26]
    times=[0,.144,.269,.308,.385,.468,.511,.56,.653,.774,.916,1]
    frame=curve(times,ticks,u)
    src=evaluate(KEY,frame/26);mirror=np.array([-1.,1.,1.])
    def point(name):
        return lowpass(src[name][:,:3,3]*mirror,2)
    r,l=point('handslot.l'),point('handslot.r')
    handmid=(r+l)/2
    shoulder=(point('upperarm.l')+point('upperarm.r'))*.5
    q,root=donor(KEY,frame/26,True)
    q=R.from_matrix(lowpass(q,1.92).reshape(-1,3,3)).as_matrix().reshape(q.shape)
    active=window(u,.016,.25,.715,.975)
    lift=smooth_peak(u,.01,.295,.50)
    drive=smooth_peak(u,.26,.49,.765)
    coast=smooth_peak(u,.445,.65,.91)
    idle=np.broadcast_to(q0,q.shape)
    for j,amount in [(1,.74),(2,.82),(3,.85),(4,.82),(5,.63),(6,.46),(11,.82),(34,.82)]:
        q[:,j]=blend(idle[:,j],q[:,j],active*amount)
        q[:,j]=spin((3*lift+9*drive+5*coast)*amount,0,0)@q[:,j]
    h=p0[1]+lowpass(root,1.95)*col(.48*active,.58*active,.88*active)
    h+=col(-.035*lift,-.057*lift-.041*drive-.045*coast,.038*drive-.057*lift)
    # The source has a gathering step followed by the right foot planting.
    # Anchor the shoe between steps. Keep the ground plane in world space.
    feet=[]
    for j,side in [(7,'r'),(30,'l')]:
        f=point('foot.'+side);rel=f-f[:1]
        end=p0[j+2]+rel*col(.46*active,0,.84*active)
        if j==30:
            end[:,1]+=.041*smooth_peak(u,.045,.139,.268)+.083*smooth_peak(u,.286,.378,.488)+.045*smooth_peak(u,.717,.825,.962)
        else:end[:]=p0[j+2]
        q[:,j+2:j+4]=q0[j+2:j+4]
        feet.append(end)
    # Convert the source's two hand positions into the new character's reach.
    # Grip direction is expressed relative to the starting hand line.
    span=unit(r-l)
    yaw=turn(span);yaw=lowpass(yaw,2.65)
    delta=yaw-yaw[0]
    az=turn(m0[None,:,1])[0]+active*1.21*delta
    rest=np.degrees(np.arcsin(m0[1,1]))
    pitch=rest+active*(np.degrees(np.arcsin(span[:,1]))-rest)+17*lift-11*drive-21*coast
    axis=ray(az,pitch)
    rel=handmid-shoulder
    reach=turn(rel)
    radius=.225+norm(rel[:,[0,2]])*.246+.115*drive+.018*active
    center=radius[:,None]*ray(.70*reach,0)
    center[:,2]+=.047*lift+.036*coast
    center[:,1]=rel[:,1]*.63+.126*lift+.096*drive-.056*coast
    offset=o0-.5*(p0[12]+p0[35])
    center=mix(np.broadcast_to(offset,center.shape),center,active)
    poles=np.stack([point('lowerarm.r')-point('upperarm.r'),point('lowerarm.l')-point('upperarm.l')],axis=1)
    return dict(t=t,u=u,h=h,q=q,feet=np.array(feet),active=active,center=center,axis=axis,poles=poles,sourceFrame=frame)

def fit(ver,payload,shape=((-34,0,.43,.206,.158),(8,0,.50,.214,.17))):

    d={k:v.copy() for k,v in payload.items()}
    t,u,h,q,feet,active,center,axis,poles=[d[k] for k in ('t','u','h','q','feet','active','center','axis','poles')]
    p0,q0,key0,o0,m0=start(ver)
    axis=unit(axis)
    for j,target in zip((7,30),feet):
        base=h+mul(q[:,1],POS[j]-POS[1])
        height=np.sqrt(np.maximum(.09,.704**2-norm((target-base)[:,[0,2]])**2))
        h[:,1]-=np.maximum(0,base[:,1]-target[:,1]-height)
    for j,s,target in zip((7,30),(1,-1),feet):
        base=h+mul(q[:,1],POS[j]-POS[1])
        pole=base+mul(q[:,j],POS[j+1]-POS[j])+[s*.09,0,.38]
        solve(q,j,base,target,pole)
    h[:,1]+=np.maximum(0,.001-floor(q,fk(q,h)))
    p=fk(q,h)
    origin=.5*(p[:,12]+p[:,35])+center
    arms=[]
    for i,(j,s,station0,station1) in enumerate(((14,1,STATIONS[0],STATIONS[0]),(37,-1,STATIONS[1],STATIONS[1]))):
        station=(station0+(station1-station0)*active)[:,None]
        original=aim(m0[:,1],axis)@q0[j]
        # The grip is a line constraint. Roll the wrists so the knuckles clear the guard.
        offset,turning,*_=shape[i]
        rotation=np.radians(offset+turning*window(u,.245,.51,.73,.94))*active
        wrist=R.from_rotvec(axis*rotation[:,None]).as_matrix()@original
        delta=station*axis-palm_offset(wrist,s)
        base=p[:,j-2]
        arms.append((base,delta,wrist))
    # Joint reach, never an independently keyed sword transform.
    for step in range(12):
        for base,delta,wrist in arms:
            v=origin+delta-base
            length=norm(v)
            origin+=unit(v)*(np.clip(length,.164,.450)-length)[:,None]
    err=0
    for i,(j,s) in enumerate(((14,1),(37,-1))):
        base,delta,wrist=arms[i]
        goal=origin+delta
        _,_,b1,b2,b3=shape[i]
        hint=mul(q[:,4],[s*b1,-b2,-b3])+.32*poles[:,i]
        pole=base+mix(np.broadcast_to(p0[j-1]-p0[j-2],hint.shape),hint,active)
        target=solve(q,j-2,base,goal,pole)
        err=max(err,float(norm(target-goal).max()))
        fingers(q,j,s,wrist)
    # Exact equipped idle at entry and exit, including the forearm twist.
    idle=np.broadcast_to(q0,q.shape)
    for j in [7,8,30,31,12,13,35,36]:
        if j in (7,8,30,31):
            q[:,j]=blend(idle[:,j],q[:,j],window(u,.015,.12,.876,.986))
        else:
            # Use the solved directions and bring the residual twist to the idle.
            v=aim(idle[:,j,:,0],q[:,j,:,0])@q0[j]
            q[:,j]=v
    support=np.maximum(0,-floor(q,fk(q,h)))
    h[:,1]+=support
    origin[:,1]+=support
    pose=fk(q,h)
    # Orient the actual sharp edge in the plane of travel.
    tip=origin+1.4966*axis
    velocity=np.gradient(tip,t,axis=0)
    k0=np.argmax(np.where((u>.31)&(u<.55),tip[:,2]-.9*abs(tip[:,0]),-5))
    v=unit(velocity-dot(velocity,axis)[:,None]*axis)
    home=aim(m0[:,1],axis)@m0
    facing=home[:,:,2]
    angle=np.unwrap(np.arctan2(dot(axis,np.cross(facing,v)),dot(v,facing)))
    angle-=np.pi*np.round(angle[k0]/np.pi)
    lo,hi=np.searchsorted(u,[.335,.531])
    roll=np.interp(u,u[lo:hi],angle[lo:hi])
    roll=lowpass(roll,1.15)*window(u,.052,.352,.498,.944)
    mat=R.from_rotvec(axis*roll[:,None]).as_matrix()@home
    items={};emit(items,key0,origin,mat)
    if ver=='A':
        # Slow the withdrawal, retaining the entire motion and smooth endpoints.
        stride=norm(np.diff(tip,axis=0))
        weights=np.maximum(1,stride/np.diff(t)/5.4*ramp(u[:-1],.61,.69))
        t=np.r_[0,np.cumsum(np.diff(t)*lowpass(weights,2.1))]
    event=dict(mode='melee',key=key0,tick=int(k0),at=float(t[k0]),times=t.tolist(),reach=float(tip[k0,2]),
               trajectory=tip.tolist(),base=(origin+.225*axis).tolist())
    return t,pose,q,items,event,err

def bake(ver,d):
    t,p,q,it,e,err=fit(ver,d)
    assert err<.0001,err
    # Preserve the seven independent animations byte for byte, including their original times.
    src,b,off=filedata(ver,STEM)
    doc=Asset()
    doc.doc=copy.deepcopy(src)
    doc.bin=bytearray(b[off:]);doc.cache={}
    doc.props={next(iter(it)):54}
    old=doc.doc['animations']
    ix=next(i for i,c in enumerate(old) if c['name']=='attack')
    m=old[ix]['extras']
    m.update(hips=p[:,1].round(7).tolist(),duration=float(t[-1]),frames=len(t),floorMin=float(floor(q,p).min()),
      travel=0.,event=e,gripError=err,sourceFrame=d['sourceFrame'].tolist(),revision=2,
      note='大劍重製 2　·　KayKit 雙手橫斬　·　'+('雙手重定向' if ver=='A' else '重心與收勢精修'))
    doc.take('attack',t,(p,q),it,m);old[ix]=old.pop()
    doc.doc['asset']['extras'].update(revision=2,control=sha(OUT/ver/(STEM+'.glb')),donor=KEY,mirror=True)
    dest=OUT/ver/(SLOT+'.glb')
    tmp=dest.with_suffix('.partial')
    doc.save(tmp);tmp.replace(dest)
    idle=next(i for i,c in enumerate(old) if c['name']=='idle')
    itime,ip,iq,items,im=rest(ver)
    im['revision']=2
    im['note']='大劍重製 2　·　待機握點與攻擊一致'
    doc.take('idle',itime,(ip,iq),items,im)
    old[idle]=old.pop()
    assert len(old)==9
    print(ver,m['id'],len(t),round(t[-1],3),e['tick'],round(e['at'],3),round(e['reach'],3),sha(dest))
if __name__=='__main__':bake('A',transfer_sweep())

