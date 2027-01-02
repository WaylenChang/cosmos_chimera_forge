"""R3. Keep the 828C sweep and footwork, solve a two-hand grip on the lab rig."""
from sweep2 import *
import sys
sys.path.insert(0,str(HERE.parent))
import rig

SLOT3='sword_2h_r3'
ARCHIVE='2a906ad40e449d642bc3d70e1566a4844c753d3535855db4e53be1dea7fe7a95'
R2='492af668becbe2fcd6a6ebbac92ecf2e40b175572b82e34d1ce6e9d36ab03a85'
DEST=OUT/'B'/(SLOT3+'.glb')
ACTION='chr_atk_sword_2h_sweep_r'
def remake():
    assert sha(LEGACY/(STEM+'.json.gz'))==ARCHIVE
    assert sha(OUT/'B'/(SLOT+'.glb'))==R2
    source=rig.readzip(STEM)['attack']
    pos,rot,items=rig.unpack(source)
    assert source['id']==ACTION and len(pos)==65
    prop=next(iter(items.values()))
    mat=matrix(prop[:,3:7])
    src=np.arange(len(pos))
    x=np.linspace(0,64,257)
    t=x/30
    def read(v):
        return CubicSpline(src,v,bc_type='clamped')(x)
    # Preserve the world rotation of each segment relative to the project bind pose.
    old=rot@rig.BIND[:,:3,:3].transpose(0,2,1)
    q=np.stack([Slerp(src,R.from_matrix(j))(x).as_matrix() for j in old.transpose(1,0,2,3)],axis=1)
    close=quint((x-49)/14)
    q=blend(q,np.broadcast_to(q[0],q.shape),close)
    hip=read(pos[:,1]-[0,0,pos[0,1,2]])
    hip=mix(hip,np.broadcast_to(hip[0],hip.shape),quint((x-59)/4))
    # The lab sole is shorter. Ground the support foot without changing horizontal travel.
    hip[:,1]+=.0015-floor(q,fk(q,hip))
    p=fk(q,hip)
    # Pass the swinging foot outside the support boot while turning through the rear.
    # Keep the original landing, support ankle and the full upper-body turn.
    arc=window(x,9,15,20,27)
    angle=np.deg2rad((x-15)*15)
    shift=arc[:,None]*col(-.165*np.cos(angle),.024,-.155*np.sin(angle))
    solve(q,7,p[:,7],p[:,9]+shift,p[:,8]+.64*shift)
    p=fk(q,hip)
    c=q[:,4]
    down=smooth_peak(x,30,44,57)
    load=smooth_peak(x,8,26,35)
    drive=smooth_peak(x,26,35,44)
    ready=1-window(x,5,18,47,62)
    # Carry the 828C hand centre in the moving chest frame with extra room for longer arms.
    rel=mul(old[:,4].transpose(0,2,1),prop[:,:3]-.5*(pos[:,12]+pos[:,35]))
    hold=read(rel)
    hold=mix(hold,np.broadcast_to(hold[0],hold.shape),close)
    hold+=col(.011*drive,.025+.027*load+.016*down,.083-.017*drive)
    origin=.5*(p[:,12]+p[:,35])+mul(c,hold)
    axis0=mat[:,:,1]
    yaw=read(turn(axis0))
    yaw+=32*(1-window(x,6,18,35,49))
    yaw=yaw*(1-close)+(yaw[0]-360)*close
    pitch=read(np.rad2deg(np.arcsin(axis0[:,1])))+4*ready+3*load+8*down
    pitch=pitch*(1-close)+pitch[0]*close
    axis=ray(yaw,pitch)
    side=unit(np.cross([0,1,0],axis))
    up=np.cross(axis,side)
    arms=[]
    for j,s,station in [(14,1,STATIONS[0]),(37,-1,STATIONS[1])]:
        # Both palm axes follow the same shaft. Roll around it with the forearm.
        deg=(1-74*load-5*drive+52*down+6*ready) if s==1 else (106-10*load+3*down+6*ready)
        angle=np.deg2rad(deg)[:,None]
        forward=s*(np.cos(angle)*up+np.sin(angle)*side)
        wrist=np.stack([forward,np.cross(axis,forward),axis],axis=2)
        if s==1:
            wrist=wrist@spin(0,-14-8*down-5*load,0)
        delta=station*axis-palm_offset(wrist,s)
        arms.append((j,s,wrist,delta))
    for _ in range(12):
        for j,s,wrist,delta in arms:
            v=origin+delta-p[:,j-2]
            origin-=unit(v)*np.maximum(0,norm(v)-.449)[:,None]
    for j,s,wrist,delta in arms:
        base=p[:,j-2]
        hint=mul(c,[s*.26,-.48,-.10] if s==1 else [-.37,-.32,-.10])+.55*(p[:,j-1]-base)
        oldq=q[:,j-2:j].copy()
        goal=origin+delta
        actual=solve(q,j-2,base,goal,base+hint)
        assert norm(goal-actual).max()<1e-5
        for i,k in enumerate([j-2,j-1]):
            q[:,k]=aim(oldq[:,i,:,0],q[:,k,:,0])@oldq[:,i]
        fingers(q,j,s,wrist)
    p=fk(q,hip)
    gap=max(norm(p[:,j]+palm_offset(q[:,j],s)-origin-station*axis).max()
            for j,s,station in [(14,1,STATIONS[0]),(37,-1,STATIONS[1])])
    assert gap<.00001,gap
    # Aim the cutting edge along the actual transverse velocity of the tip.
    tip=origin+1.496625*axis
    tangent=np.gradient(tip,t,axis=0)
    transverse=unit(tangent-dot(tangent,axis)[:,None]*axis)
    roll=np.arctan2(dot(transverse,up),-dot(transverse,side))
    k=np.argmax(np.where((x>30)&(x<40),tip[:,2]-abs(tip[:,0]),-10))
    mid=(x>=30)&(x<=39)
    roll=lowpass(np.interp(x,x[mid],roll[mid]),1.2)*window(x,12,31,38,52)
    edge=-np.cos(roll[:,None])*side+np.sin(roll[:,None])*up
    sword=np.stack([np.cross(axis,edge),axis,edge],axis=2)
    key=next(iter(items));it={};emit(it,key,origin,sword)
    event=dict(mode='melee',key=key,tick=int(k),at=float(t[k]),times=t.tolist(),reach=float(tip[k,2]),
               trajectory=tip.tolist(),base=(origin+.225*axis).tolist())
    return t,p,q,it,event,gap

def bake_sweep(result,revision,dest,note,**lineage):
    t,p,q,it,e,err=result
    doc=Asset()
    src,b,off=filedata('B',SLOT)
    doc.doc=copy.deepcopy(src)
    doc.bin=bytearray(b[off:]);doc.cache={};doc.props={next(iter(it)):54}
    old=doc.doc['animations']
    for role in ['attack','idle']:
        ix=next(i for i,c in enumerate(old) if c['name']==role)
        meta=old[ix]['extras']
        meta.pop('sourceFrame',None)
        meta.update(revision=revision,source='828C',donors=[ACTION],note=note)
        if role=='attack':
            meta.update(hips=p[:,1].tolist(),duration=float(t[-1]),frames=len(t),event=e,travel=0.,
                        floorMin=float(floor(q,p).min()),gripError=float(err))
            doc.take('attack',t,(p,q),it,meta)
        else:
            times=np.array([0.,meta['duration']])
            meta.update(hips=p[[0,0],1].tolist(),frames=2,gripError=float(err),floorMin=float(floor(q,p)[0]))
            doc.take('idle',times,(p[[0,0]],q[[0,0]]),{k:v[[0,0]] for k,v in it.items()},meta)
        old[ix]=old.pop()
    assert len(old)==9
    doc.doc['asset']['extras'].update(revision=revision,parent=R2,donor=ACTION,projectCapture=ARCHIVE,mirror=False,**lineage)
    tmp=dest.with_suffix('.partial')
    doc.save(tmp);tmp.replace(dest)
    print(dest.name,len(t),round(e['at'],4),round(e['reach'],3),sha(dest))
def bake3():
    bake_sweep(remake(),3,DEST,'828C 轉身橫斬 · R3 雙手握持與刃向')
if __name__=='__main__':bake3()

