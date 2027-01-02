from sweep_audit import *
from collections import defaultdict
import gzip,hashlib

def measure(v,role='attack',stem=SLOT):
 d,b,off=filedata(v,stem)
 def attr(j):
  a=d['accessors'][j];view=d['bufferViews'][a['bufferView']]
  return np.frombuffer(b,{5126:'<f',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],a['count']*dict(SCALAR=1,VEC3=3,VEC4=4,MAT4=16)[a['type']],off+view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
 props=[m['primitives'][0]for m in d['meshes'][:2]]
 V,W=[attr(m['attributes']['POSITION']).astype(float) for m in props]
 I,J=[attr(m['indices']).reshape(-1,3)for m in props]
 owners=attr(props[0]['attributes']['JOINTS_0'])[:,0]
 assert np.all(attr(props[0]['attributes']['WEIGHTS_0'])[:,0]==1)
 ib=attr(d['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 t,p,q,it,meta=get(v,stem,role)
 a=next(a for a in d['animations'] if a['name']==role)
 prop={c['target']['path']:attr(a['samplers'][c['sampler']]['output']) for c in a['channels'] if c['target']['node']==54}
 o=np.broadcast_to(prop['translation'],(len(t),3))
 m=matrix(np.broadcast_to(prop['rotation'],(len(t),4)))
 assert np.allclose(prop['scale'],1) and np.all(owners[I][:,:1]==owners[I])
 assert d['skins'][0]['joints']==list(range(53))
 assert d['nodes'][54]['mesh']==1 and d['nodes'][54]['name']=='Tool54_Kit499sword'
 for c in a['channels']:
  if c['target']['node']>54 and c['target']['path']=='scale':
   assert not np.any(attr(a['samplers'][c['sampler']]['output']))
 if v=='oldA':
  source=json.loads(gzip.decompress((LEGACY/'sword_2h.json.gz').read_bytes()))['attack']
  assert meta['id']==source['id']=='chr_atk_sword_2h_sweep_r'
  vr=floats(source['poses']).reshape(len(t),-1)
  pos=vr[:,:53*7].reshape(len(t),53,7)[:,:,:3]
  hold=vr[:,53*7:53*7+8]
  shift=[0,0,pos[0,1,2]]
  assert norm(p[:,1:]-pos[:,1:]+shift).max()<1e-5 and norm(o-hold[:,:3]+shift).max()<1e-5
  assert np.max(abs(m-matrix(hold[:,3:7])))<1e-5 and np.allclose(t,np.arange(len(t))/30)
 else:assert meta['revision']==2
 bind=mul(ib[owners,:3,:3].astype(float),V)+ib[owners,:3,3]
 Y=W[J]
 ti=np.linspace(0,t[-1],505)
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
  x=(pi[sl][:,owners]+mul(qi[sl][:,owners],bind)-os[sl,None])@ms[sl]
  for tris,weapon,kind in [(body,Y,'body'),(hands,sharp,'blade'),(hands,guard,'guard')]:
   for j,tag,joint,y in collisions(x,tris,weapon,owners):
    groups[kind+'/'+tag+'/'+joint].add(k+j)
  for z,one in enumerate(x):
   for title,i1,i2 in pairs:
    if cross(one,i1,i2):arms[title].add(k+z)
  if k%120==0: print('Mesh samples',min(k+24,len(ti)),'/',len(ti),flush=True)
 def summary(g):return {k:dict(count=len(ix),ranges=ranges(ix),first=float(ti[min(ix)]),last=float(ti[max(ix)])) for k,ix in g.items()}
 tip=os+ms[:,:,1]*W[:,1].max()
 speed=norm(np.diff(tip,axis=0))/np.diff(ti)
 # Compare passes across the same world-space plane; discard the return pass.
 passes=np.flatnonzero(tip[:-1,0]*tip[1:,0]<=0)
 j=passes[np.argmax(tip[passes,2])]
 weight=tip[j,0]/(tip[j,0]-tip[j+1,0])
 tm=ti[j]+weight*(ti[j+1]-ti[j])
 direction=(tip[j+1]-tip[j])@ms[j]
 n=int(np.argmin(abs(ti-meta['event']['at'])))
 local=(tip[n+1]-tip[n-1])@ms[n]
 def edge(u):return np.degrees(np.arctan2(abs(u[0]),abs(u[2])))
 report=dict(version=v,sha256=hashlib.sha256(b).hexdigest(),id=meta['id'],keys=len(t),samples=len(ti),
  weapon=hashlib.sha256(Y.tobytes()).hexdigest(),duration=t[-1],marker=meta['event']['at'],
  forwardCross=tm,forwardHeight=tip[j,1],crossDX=np.sign(tip[j+1,0]-tip[j,0]),peakSpeed=speed.max(),
  pelvisZRange=np.ptp(pi[:,1,2]),pelvisYRange=np.ptp(pi[:,1,1]),pelvisDrop=pi[0,1,1]-pi[:,1,1].min(),
  armLength=norm(p[0,13]-p[0,12])+norm(p[0,14]-p[0,13]),tipMinY=tip[:,1].min(),tipMaxZ=tip[:,2].max(),
  tipMinZ=tip[:,2].min(),tipEndOffset=norm(tip[-1]-tip[0]),edgeAtMarker=edge(local),edgeAtCross=edge(direction),
  contacts=summary(groups),armChecks=summary(arms))
 print(json.dumps(report),flush=True)
 return report
if __name__=='__main__':
 rows=[measure('oldA',stem=STEM),measure('B')]
 assert rows[0]['weapon']==rows[1]['weapon']
 (WORK/'project-vs-r2.json').write_text(json.dumps(rows,indent=2),encoding='utf8')

