"""Reference-only mono lifting. Do not promote these studies to the equipped clips."""
from rig import *
import subprocess
cache=ROOT/'.local/pose-lab'
sources=json.loads((HERE.parent/'sources.json').read_bytes())
KEYS=['takeGuard','takeJump','soloArc','takeBoom','takeCatch','takeTrap','takePort','soloHip']
# frame keypoint indices and projected H36M indices
pair=[(1,11,12),(2,14,35),(3,12,13),(4,15,36),(5,13,14),(6,16,37),
      (7,4,7),(8,1,30),(9,5,8),(10,2,31),(11,6,9),(12,3,32)]
def unit(v):
    return v/np.maximum(1e-8,np.linalg.norm(v,axis=-1,keepdims=True))
def basis(x,y):
    y=unit(y);z=unit(np.cross(x,y));x=unit(np.cross(y,z))
    return np.stack([x,y,z],-1)
def smooth(a,s):
    return gaussian_filter1d(a,s,axis=0,mode='nearest')
def point_to(template,v):
    # Swing, carrying twist in the transported parent basis.
    a=unit(template);b=unit(v)
    cross=np.cross(a,b);angle=np.arctan2(np.linalg.norm(cross,axis=-1),np.sum(a*b,-1))
    return R.from_rotvec(unit(cross)*angle[:,None]).as_matrix()
def project(k):
    o=json.loads((cache/(k+'.json')).read_bytes())
    path=cache/(k+'.mp4')
    assert sha(path)==o['sha256']
    dims=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','json',str(path)]))['streams'][0]
    ar=dims['width']/dims['height']
    frames=o['frames'];layer=o['pose3d']['layers']['A']
    assert len(layer)==len(frames)==o['valid'] and all(j and j[0] for j in layer)
    xy=np.array([j[1] for j in frames])
    t=np.array([j[0] for j in frames],float)*.001
    assert t[0]==0 and np.all(np.diff(t)>0)
    raw=np.array([j[2] for j in layer]).reshape(-1,17,3)*[1,-1,-1]
    assert np.isfinite(raw).all()
    screen=(xy[:,:,:2]-.5)*[ar,-1]
    hip=screen[:,[7,8]].mean(1)
    span=np.linalg.norm(screen[:,[1,2]].mean(1)-hip,axis=1)
    scale=.445/np.median(span)
    assert .5<scale<20
    xy[:,:,:2]=screen*scale
    return o,xy,raw,t,scale,ar

def solve(xy,raw,refine):
    n=len(raw)
    p=smooth(raw,.58 if refine else .25)
    span=np.linalg.norm(p[:,8]-p[:,0],axis=-1)
    p=p*(.444/np.median(span))
    hips=xy[:,[7,8],:2].mean(1)
    base=np.zeros((n,3))
    base[:,:2]=smooth(hips,.72 if refine else .28)
    base[:,1]+=.84-np.median(hips[:,1])
    base[:,0]-=np.mean(hips[:,0])
    if refine:
        # Match the screen-plane direction where confidence is high, retain measured depth.
        for i,h,j in pair:
            v=xy[:,i,:2]-hips;w=np.clip((xy[:,i,2]-.23)*1.35,0,.94)
            p[:,h,:2]+=w[:,None]*(v-p[:,h,:2])
        p[:,8,:2]=p[:,[11,14],:2].mean(1)
        p=smooth(p,.48)
    pelvis=basis(p[:,4]-p[:,1],p[:,8]-p[:,0])
    chest=basis(p[:,11]-p[:,14],p[:,8]-p[:,0])
    world=np.tile(np.eye(3),(n,N,1,1))
    world[:,1]=pelvis
    rel=R.from_matrix(pelvis.transpose(0,2,1)@chest).as_rotvec()
    for j,u in [(2,.3),(3,.68),(4,1),(11,1),(34,1)]:
        world[:,j]=pelvis@R.from_rotvec(rel*u).as_matrix()
    # The neck follows the upper spine. Prefer visible nose direction for the head.
    for j in (5,6):world[:,j]=chest
    nose=xy[:,0,:2]-xy[:,[1,2],:2].mean(1)
    turn=np.clip(nose[:,0]/.14,-1,1)
    facing=chest[:,:,2].copy()
    facing[:,0]=.5*facing[:,0]+.5*turn
    world[:,6]=basis(np.cross(chest[:,:,1],facing),chest[:,:,1])
    for j,a,b in [(7,4,5),(8,5,6),(30,1,2),(31,2,3),(12,11,12),(13,12,13),(35,14,15),(36,15,16)]:
        parent=world[:,PARENTS[j]]
        start=parent@(POS[j+1]-POS[j])
        direction=p[:,b]-p[:,a]
        world[:,j]=point_to(start,direction)@parent
    for i,j in [(9,11),(32,12)]:
        f=pelvis[:,:,2].copy()
        toe=xy[:,j+2,0]-xy[:,j,0]
        w=np.clip(xy[:,j+2,2],0,.88)
        f[:,0]=w*np.clip(toe/.15,-1,1)+(1-w)*f[:,0]
        f[:,1]=0
        upright=np.tile([0,1,0],(n,1))
        world[:,i]=world[:,i+1]=basis(np.cross(upright,f),upright)
    for i in (14,37):
        for j in range(i,i+16):world[:,j]=world[:,i-1]
    rot=world@BIND[None,:,:3,:3]
    xyz=fk(rot,base)
    # Normalized orthographic residual on visible limb landmarks only.
    e=[];wrist=[]
    for i,h,j in pair:
        dif=xyz[:,j,:2]-base[:,:2]-(xy[:,i,:2]-hips)
        valid=xy[:,i,2]>=.55
        values=np.linalg.norm(dif[valid],axis=-1)/1.62
        e.extend(values)
        if i in (5,6):wrist.extend(values)
    return xyz,rot,dict(mean=round(100*np.mean(e),3),wrist=round(100*np.mean(wrist),3) if wrist else None,points=len(e))
def build():
    folder=OUT/'video';folder.mkdir(exist_ok=True)
    rows=[]
    for k in KEYS:
        o,xy,raw,t,scale,ar=project(k);doc=Asset();clips={}
        for role in ('A','B'):
            xyz,rot,score=solve(xy,raw,role=='B')
            meta=dict(id=k,label='A　單眼三維' if role=='A' else 'B　影像平面校正',frames=len(t),duration=float(t[-1]),source=o['pose3d']['model'],score=score,
                      hash=o['sha256'],annotation=sha(cache/(k+'.json')),lifting=o['pose3d']['sha256'])
            doc.take(role,t,(xyz,rot),{},meta);clips[role]=meta
        target=folder/(k+'.glb');doc.save(target)
        shift=xy[:,[7,8],:2].mean(1)
        entry=dict(key=k,stem=k,label=sources[k][0],source=sources[k][1],sha256=sha(target),clips=clips,
                   height=scale,aspect=ar,center=[float(-shift[:,0].mean()),float(.84-np.median(shift[:,1])),0],
                   note='原始動作研究，手指與足向為推估。未掛武器。')
        rows.append(entry)
        print(k,round(scale,2),[c['score'] for c in clips.values()],flush=True)
    (folder/'manifest.json').write_text(json.dumps(dict(rows=rows),ensure_ascii=False,allow_nan=False),encoding='utf8')
if __name__=='__main__':build()

