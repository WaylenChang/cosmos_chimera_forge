import numpy as np
from mathutils.kdtree import KDTree
class ClothLayers:
    def __init__(self,rest,triangles):
        co,unique,ids=np.unique(rest.round(6),axis=0,return_index=True,return_inverse=True);ids=ids.ravel();pts=rest[unique];tree=KDTree(len(pts))
        for i,v in enumerate(pts):tree.insert(v,i)
        tree.balance();mate=np.array([tree.find_n(v,2)[1][1] for v in pts]);assert np.all(mate[mate]==np.arange(len(pts)))
        left=np.flatnonzero(np.arange(len(pts))<mate);right=mate[left];self.pairs=unique[np.stack((left,right),axis=1)]
        pi=np.zeros(len(pts),int);pi[left]=pi[right]=np.arange(len(left));self.ids=pi[ids];self.sign=np.where(ids==left[self.ids],-.5,.5)[:,None]
        self.offset=pts[right]-pts[left];self.thick=np.linalg.norm(self.offset,axis=1)
        mid=self.mid(rest);faces=np.unique(np.sort(self.ids[triangles],axis=1),axis=0);self.tri=faces[(faces[:,1]>faces[:,0])&(faces[:,2]>faces[:,1])]
        axes=self.axes(mid)
        self.local=np.einsum('tij,tkj->tki',axes,self.offset[self.tri])
        self.edges=np.unique(np.sort(np.concatenate((self.tri[:,[0,1]],self.tri[:,[1,2]],self.tri[:,[2,0]])),axis=1),axis=0)
        u,v=self.edges.T;self.length=np.linalg.norm(mid[u]-mid[v],axis=1)
    def mid(self,x):return x[self.pairs].mean(1)
    def axes(self,mid):
        p=mid[self.tri];a=p[:,1]-p[:,0];a/=np.maximum(1e-12,np.linalg.norm(a,axis=1)[:,None]);n=np.cross(a,p[:,2]-p[:,0]);n/=np.maximum(1e-12,np.linalg.norm(n,axis=1)[:,None]);return np.stack((a,np.cross(n,a),n),axis=1)
    def shell(self,mid):
        t=np.einsum('tki,tij->tkj',self.local,self.axes(mid));off=np.zeros((len(mid),3))
        for j in range(3):np.add.at(off,self.tri[:,j],t[:,j])
        off*=self.thick[:,None]/np.maximum(1e-12,np.linalg.norm(off,axis=1)[:,None]);return mid[self.ids]+self.sign*off[self.ids]
