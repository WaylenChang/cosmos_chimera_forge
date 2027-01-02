"""Dense GLB readback of the project-driven R3 strike, with per-joint grip and edge tests."""
from sweep_audit import *
from sweep3 import SLOT3, DEST, R2, ACTION, STATIONS, ARCHIVE
from collections import defaultdict

def measure(stem=SLOT3,dest=DEST,revision=3,*,offset=palm_offset):
 t,p,q,o,m,X,I,Y,owners,meta=data('B',stem=stem)
 doc,b,off=filedata('B',stem)
 ref,prior,start=filedata('B',SLOT)
 assert sha(OUT/'B'/(SLOT+'.glb'))==R2 and doc['asset']['extras']['projectCapture']==ARCHIVE
 assert b[off:off+len(prior)-start]==prior[start:]
 def unchanged(g):return [a for a in g['animations'] if a['name'] not in ('attack','idle')]
 assert unchanged(doc)==unchanged(ref) and len(unchanged(doc))==7
 assert meta['revision']==revision and meta['id']==ACTION and meta['source']=='828C'
 assert np.all(owners==BODY['JOINTS_0'][:,0]) and np.all(I==INDEX.reshape(-1,3))
 bind=BODY['POSITION']-POS[owners]
 _,ip,iq,it,_=get('B',stem,'idle')
 held=next(iter(it.values()))
 assert np.max(abs(p[[0,-1]]-ip))<1e-6 and np.max(abs(q[[0,-1]]-iq))<1e-6
 assert np.max(abs(o[[0,-1]]-held[:,:3]))<1e-6 and np.max(abs(m[[0,-1]]-matrix(held[:,3:7])))<1e-6
 W=Y.reshape(-1,3)
 ti=np.interp(np.linspace(0,len(t)-1,(len(t)-1)*4+1),np.arange(len(t)),t)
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
 assert np.max(abs(pi[::4]-p))<1e-6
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
     ('right forearm + torso',faces(36,52),faces(1,6)), ('left leg + right leg',faces(7,10),faces(30,33)), ('left forearm + legs',faces(13,29),np.vstack((faces(7,10),faces(30,33)))), ('right forearm + legs',faces(36,52),np.vstack((faces(7,10),faces(30,33))))]
 if revision>=4:
  for j,s in [(12,1),(35,-1)]:
   tri=faces(j,j)
   distal=tri[((BODY['POSITION'][tri][:,:,0]-POS[j,0])*s).min(1)>.105]
   pairs.extend([(BONES[j]+' distal + torso',distal,faces(1,6)),(BONES[j]+' + head',tri,faces(5,6))])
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
 report=dict(version='R'+str(revision),sha256=sha(dest),id=meta['id'],keys=len(t),samples=len(ti),
  weapon=meta['event']['key'],duration=t[-1],marker=meta['event']['at'],
  forwardCross=tm,forwardHeight=tip[j,1],crossDX=np.sign(tip[j+1,0]-tip[j,0]),peakSpeed=speed.max(),
  pelvisZRange=np.ptp(pi[:,1,2]),pelvisYRange=np.ptp(pi[:,1,1]),pelvisDrop=pi[0,1,1]-pi[:,1,1].min(),
  armLength=norm(p[0,13]-p[0,12])+norm(p[0,14]-p[0,13]),tipMinY=tip[:,1].min(),tipMaxZ=tip[:,2].max(),
  tipMinZ=tip[:,2].min(),tipEndOffset=norm(tip[-1]-tip[0]),edgeAtMarker=edge(local),edgeAtCross=edge(direction),
  contacts=summary(groups),armChecks=summary(arms))
 offsets=[norm(pi[:,j]+offset(qi[:,j],s)-os-ms[:,:,1]*station) for j,s,station in [(14,1,STATIONS[0]),(37,-1,STATIONS[1])]]
 report.update(gripMm=float(1000*np.max(offsets)),sole=float(floor(qi,pi).min()))
 elbows={}
 for j,s in [(14,1),(37,-1)]:
  d=unit(pi[:,j]-pi[:,j-2])
  v=pi[:,j-1]-pi[:,j-2]
  pole=mul(qi[:,4].swapaxes(-1,-2),unit(v-dot(v,d)[:,None]*d))
  bend=dot(unit(pi[:,j]-pi[:,j-1]),qi[:,j,:,0]*s)
  elbows[BONES[j]]=dict(highestRelativeToShoulder=float(v[:,1].max()),highestPoleY=float(pole[:,1].max()),
    minPoleDot=float(dot(pole[1:],pole[:-1]).min()),maxWristAngle=float(np.rad2deg(np.arccos(bend.min()))))
  assert v[:,1].max()<0 and pole[:,1].max()<0 and bend.min()>0
 report['arms']=elbows
 vel=np.gradient(tip,ti,axis=0)
 local=mul(ms.transpose(0,2,1),vel)
 errors=np.degrees(np.arctan2(abs(local[:,0]),abs(local[:,2])))
 report['edgeMaxNearMarker']=float(max(errors[abs(ti-report['marker'])<=.075]))
 report['endSpeed']=float(speed[-1])
 assert abs(tm-35/30)<.01 and report['crossDX']==-1
 assert report['tipMinY']>.02 and report['gripMm']<1.5 and report['sole']>-.001
 assert report['edgeAtMarker']<2 and report['edgeMaxNearMarker']<5
 print(json.dumps(report),flush=True)
 (WORK/f'r{revision}-validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 assert not groups and not arms
 return report
if __name__=='__main__':measure()

