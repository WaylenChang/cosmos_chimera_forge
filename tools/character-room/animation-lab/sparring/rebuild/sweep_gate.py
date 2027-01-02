"""Verify the actual reloaded GLB, including intermediate local glTF rotations."""
from sweep_audit import *
from sweep2 import KEY
from collections import defaultdict

def check(v):
 t,p,q,o,m,X,I,Y,owners,meta=data(v)
 n=len(t);ts=np.linspace(0,n-1,4*(n-1)+1);ti=np.interp(ts,np.arange(n),t)
 bpos=np.zeros_like(p);bpos[:,0]=p[:,0]
 qr=q.copy()
 for j,parent in enumerate(PARENTS):
  if parent<0:continue
  qr[:,j]=q[:,parent].transpose(0,2,1)@q[:,j]
  bpos[:,j]=mul(q[:,parent].transpose(0,2,1),p[:,j]-p[:,parent])
 def interp(a):return np.stack([np.interp(ti,t,x) for x in a.T],1)
 def rot(m):return Slerp(t,R.from_matrix(m))(ti).as_matrix()
 pi=np.zeros((len(ti),53,3));qi=np.zeros((len(ti),53,3,3))
 for j,parent in enumerate(PARENTS):
  if parent<0:pi[:,j]=interp(bpos[:,j]);qi[:,j]=rot(qr[:,j])
  else:
   pi[:,j]=pi[:,parent]+mul(qi[:,parent],interp(bpos[:,j]))
   qi[:,j]=qi[:,parent]@rot(qr[:,j])
 assert np.max(np.abs(pi[::4]-p))<1e-5

 item=OUT/v/(SLOT+'.glb')
 src=OUT/v/(STEM+'.glb')
 player=json.loads((WORK/(v+'-play.json')).read_bytes())
 assert player['sha']==sha(item)
 original,bb,b0=filedata(v,STEM)
 revised,raw,b1=filedata(v,SLOT)
 assert raw[b1:b1+len(bb)-b0]==bb[b0:]
 assert revised['nodes']==original['nodes'] and revised['meshes']==original['meshes']
 assert [a for a in original['animations'] if a['name'] not in ('attack','idle')]==[a for a in revised['animations'] if a['name'] not in ('attack','idle')]
 assert np.all(owners==BODY['JOINTS_0'][:,0])
 assert np.all(I==INDEX.reshape(-1,3))
 assert np.all(owners[I][:,0:1]==owners[I])
 assert np.allclose(np.linalg.norm(Y,axis=2).max(),1.4966,atol=.0001)
 palm=np.isin(owners[I[:,0]],np.r_[14:30,37:53])
 body=I[~palm];hands=I[palm]
 os=interp(o);ms=rot(m)
 groups=defaultdict(set)
 arms=defaultdict(set)
 def cross(X,I,J):
  # Cull by both objects, then by triangles in both directions.
  A=X[I];B=X[J]
  lo=A.min(1);hi=A.max(1);u=B.min(1);w=B.max(1)
  aa=np.flatnonzero(((lo<=w.max(0))&(hi>=u.min(0))).all(1))
  if not len(aa):return False
  bb=np.flatnonzero(((u<=hi[aa].max(0))&(w>=lo[aa].min(0))).all(1))
  if not len(bb):return False
  a,b=np.where(((lo[aa,None]<=w[bb])&(hi[aa,None]>=u[bb])).all(2))
  if not len(a):return False
  T=A[aa[a]];U=B[bb[b]]
  return bool(len(intersects(T,U)[0]) or len(intersects(U,T)[0]))
 def faces(a,b):return I[(owners[I[:,0]]>=a)&(owners[I[:,0]]<=b)]
 pairs=[('two arms',faces(12,29),faces(35,52)),('left forearm + torso',faces(13,29),faces(1,6)),
     ('right forearm + torso',faces(36,52),faces(1,6))]
 # For an ordinary sword hold, contact is expected on the handle.
 # Track the hand/guard contacts separately, never discard blade contact.
 sharp=Y[Y[:,:,1].max(1)>.22]
 guard=Y[(Y[:,:,1].max(1)<=.22)&(Y[:,:,1].max(1)>.12)]
 for k in range(0,len(ti),24):
  sl=slice(k,k+24)
  x=(pi[sl][:,owners]+mul(qi[sl][:,owners],BODY['POSITION']-POS[owners])-os[sl,None])@ms[sl]
  assert np.allclose(X[k//4:k//4+len(x[::4])],x[::4],atol=0.000002)
  for tris,weapon,kind in [(body,Y,'body'),(hands,sharp,'blade'),(hands,guard,'guard')]:
   for j,tag,b,y in collisions(x,tris,weapon,owners):
    groups[kind+'/'+b].add(k+j)
  for z,one in enumerate(x):
   for title,i1,i2 in pairs:
    if cross(one,i1,i2):arms[title].add(k+z)
  if k%120==0: print('Mesh samples',min(k+24,len(ti)),'/',len(ti),flush=True)
 def summary(g):return {k:dict(count=len(ix),ranges=ranges(ix),first=float(ti[min(ix)]),last=float(ti[max(ix)])) for k,ix in g.items()}
 tip=os+ms[:,:,1]*1.4966;speed=norm(np.diff(tip,axis=0))/np.diff(ti)
 contact=meta['event']['tick']*4;local=(tip[contact+1]-tip[contact-1])@ms[contact]
 edge=float(np.degrees(np.arctan2(abs(local[0]),abs(local[2]))))
 gap=[]
 for j,s in [(14,1),(37,-1)]:
  grip=pi[:,j]+palm_offset(qi[:,j],s)
  g=mul(ms.swapaxes(-1,-2),grip-os)
  gap.append(float(norm(g[:,[0,2]]).max()))
 pose0,axes0,_,origin,rotation=start(v)
 result=dict(version=v,control=sha(src),sha=sha(item),frames=len(t),samples=len(ti),donor=meta['donors'],browser=player,
  contacts=summary(groups),armChecks=summary(arms),tipPeak=float(speed.max()),endSpeed=float(speed[-1]),endPose=float(norm(p[[0,-1]]-pose0).max()),
  gripMm=1000*max(gap),edgeError=edge,at=float(ti[contact]),duration=float(t[-1]),tipFloor=float(tip[:,1].min()),
  returnPeak=float(max(speed[int(len(ti)*.7):])),strikePeak=float(max(speed[:int(len(ti)*.6)])))
 print(json.dumps(result,ensure_ascii=False))
 (WORK/(v+'-validation.json')).write_text(json.dumps(result,indent=1),encoding='utf8')
 assert not groups and not arms,(groups.keys(),arms.keys())
 assert edge<2 and result['endPose']<.0001 and speed[-1]<.01 and result['tipFloor']>0 and result['returnPeak']<result['strikePeak']
 assert meta['donors']==[KEY] and result['gripMm']<2
if __name__=='__main__':check(sys.argv[1])

