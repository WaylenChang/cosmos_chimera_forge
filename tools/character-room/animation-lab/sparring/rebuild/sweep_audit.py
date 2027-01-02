from readback import get,filedata
from mount import *
import importlib.util,urllib.request
np.set_printoptions(suppress=True,precision=4)
from sweep2 import SLOT,WORK,STEM,start
def data(v,role='attack',stem=SLOT):
 d,b,off=filedata(v,stem)
 def attr(j):
  a=d['accessors'][j];view=d['bufferViews'][a['bufferView']]
  return np.frombuffer(b,{5126:'<f',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],a['count']*dict(SCALAR=1,VEC3=3,VEC4=4,MAT4=16)[a['type']],off+view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
 props=[m['primitives'][0]for m in d['meshes']]
 V,W=[attr(m['attributes']['POSITION']).astype(float) for m in props]
 I,J=[attr(m['indices']).reshape(-1,3)for m in props]
 owners=attr(props[0]['attributes']['JOINTS_0'])[:,0]
 assert np.all(attr(props[0]['attributes']['WEIGHTS_0'])[:,0]==1)
 ib=attr(d['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 assert np.allclose(ib[:,:3,3],-POS) and np.allclose(ib[:,:3,:3],np.eye(3))
 t,p,q,it,meta=get(v,stem,role)
 o=next(iter(it.values()));m=matrix(o[:,3:7]);h=m[:,:,1]
 assert np.allclose(o[:,7:],1)
 world=p[:,owners]+mul(q[:,owners],V-POS[owners])
 X=(world-o[:,None,:3])@m
 Y=W[J]
 return t,p,q,o[:,:3],m,X,I,Y,owners,meta

def intersects(T,U):
 # incident edges of T vs U triangles. Deduplicate is unnecessary for finding intersecting frames.
 n=T.shape[0];D=np.roll(T,-1,axis=1)-T
 f=U[:,None,1]-U[:,None,0];g=U[:,None,2]-U[:,None,0]
 r=np.cross(D,g);det=dot(f,r);s=T-U[:,None,0];a=dot(s,r);j=np.cross(s,f);b=dot(D,j);u=dot(g,j)
 sign=np.sign(det)
 mask=(abs(det)>1.e-13)&(a*sign>=0)&(b*sign>=0)&((a+b)*sign<=abs(det))&(u*sign>=0)&(u*sign<=abs(det))
 ii,kk=np.where(mask)
 return ii,T[ii,kk]+(u[ii,kk]/det[ii,kk])[:,None]*D[ii,kk]
def collisions(X,I,Y,owners):
 vmin=Y.min(1); vmax=Y.max(1)
 for j,Xj in enumerate(X):
  faces=Xj[I]
  fmin,fmax=faces.min(1),faces.max(1)
  ok=np.flatnonzero(((fmin<=vmax.max(0))&(fmax>=vmin.min(0))).all(1))
  li,ri=np.where(((fmin[ok,None]<=vmax)&(fmax[ok,None]>=vmin)).all(2))
  ii=ok[li]
  for A,B in ((faces[ii],Y[ri]),(Y[ri],faces[ii])):
   idx,pos=intersects(A,B)
   for index,xyz in zip(idx,pos):
    own=owners[I[ii[index],0]];joint=BONES[own]
    tag='blade' if vmax[ri[index],1]>.22 else 'guard' if vmax[ri[index],1]>.12 else 'handle'
    if own in range(14,30):joint='Lhand'
    if own in range(37,53):joint='Rhand'
    yield (j,tag,joint,xyz[1])
def ranges(ix):
 x=np.asarray(sorted(set(ix)));return ','.join(str(a[0])+'-'+str(a[-1]) for a in np.split(x,np.flatnonzero(np.diff(x)>1)+1))

def inspect_pose(ver,stem=SLOT):
 t,p,q,o,m,X,I,Y,owners,meta=data(ver,stem=stem)
 axis=m[:,:,1];tip=o+1.4966*axis
 s=norm(np.diff(tip,axis=0))/np.diff(t)
 e=meta['event'];k=e['tick'];local=(tip[k+1]-tip[k-1])@m[k]
 angle=np.degrees(np.arctan2(abs(local[0]),abs(local[2])))
 print('blade',k,'tip',tip[k],'speed',np.round([s[k],max(s[:k+12]),max(s[int(.72*len(t)):]),s[-1]],2),'edge',angle)
 print('driver',min(X[:,:,1].ravel()),'floor',floor(q,p).min(),'tipMin',tip[:,1].min())
 for j in [13,36]:
  bend=np.degrees(np.arccos(np.clip(dot(unit(p[:,j-1]-p[:,j]),unit(p[:,j+1]-p[:,j])),-1,1)))
  print('elbow',j,np.round([bend.min(),bend.max()],2),'max elevation',np.max(p[:,j,1]-p[:,j-1,1]))
 for a,b in [(q[:-1],q[1:]),(m[:-1],m[1:])]:
  delta=b@a.swapaxes(-1,-2)
  ang=np.degrees(np.arccos(np.clip((np.trace(delta,axis1=-2,axis2=-1)-1)*.5,-1,1)))
  print('max step',ang.max(),np.unravel_index(ang.argmax(),ang.shape))
 for j in [0,-1]:
  p0,q0,_,o0,m0=start(ver)
  print('idle',j,np.max(norm(p[j]-p0)),norm(o[j]-o0),np.max(abs(q[j]-q0)))
 use=I[~np.isin(owners[I[:,0]],np.r_[14:30,37:53])]
 hits=list(collisions(X,use,Y,owners))
 for tag,joint in sorted({(h[1],h[2]) for h in hits}):
  js=[j for j,kind,b,y in hits if kind==tag and b==joint]
  print(tag,joint,ranges(js))
 if not hits:print('clear')
 for j in [0,17,36,45,k,66,79,88,98,108,118,126]:
  if j>=len(t):continue
  print(j,round(t[j],2),round(np.degrees(np.arctan2(axis[j,0],axis[j,2]))),round(np.degrees(np.arcsin(axis[j,1]))),tip[j].round(2),round(s[min(j,len(s)-1)],2))
if __name__=='__main__':inspect_pose(sys.argv[1])

