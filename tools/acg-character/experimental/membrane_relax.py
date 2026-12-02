import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from cloth_layers import ClothLayers
class Membrane:
    def __init__(self,rest,st):
        self.layers=ClothLayers(rest,st);lay=self.layers
        self.tris=st.tolist();self.st=st;_,ids=np.unique(rest.round(5),axis=0,return_inverse=True);self.top=ids[st];self.all_edges=np.unique(np.sort(np.concatenate((st[:,[0,1]],st[:,[1,2]],st[:,[2,0]])),axis=1),axis=0)
        e=self.all_edges;l=np.linalg.norm(rest[e[:,0]]-rest[e[:,1]],axis=1);self.all_edges=e[l>.0002];self.all_l=l[l>.0002]
        self.u,self.v=lay.edges.T;self.length=lay.length
        self.restmid=lay.mid(rest);self.neighbors=np.stack([np.argsort(np.linalg.norm(self.restmid-pt,axis=1))[:26] for pt in self.restmid]);self.fade=np.clip(np.linalg.norm(self.restmid[self.neighbors]-self.restmid[:,None],axis=2)/.027,0,1)**2
        self.w=(.014/np.maximum(.006,lay.length))**2;self.diag=self.collect(self.w,self.w)
    def collect(self,neg,pos):
        size=len(self.layers.pairs);u,v=self.u,self.v
        if neg.ndim==1:return np.bincount(u,weights=neg,minlength=size)+np.bincount(v,weights=pos,minlength=size)
        return np.stack([self.collect(a,b) for a,b in zip(neg.T,pos.T)],axis=1)
    def measure(self,x):
        e=self.all_edges;ratio=np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1)/self.all_l
        return float(np.quantile(ratio,.99)),np.mean(np.maximum(0,ratio-1.105)**2+np.maximum(0,.88-ratio)**2)
    def overlaps(self,x,body):
        tree=BVHTree.FromPolygons(x.tolist(),self.tris,all_triangles=True);cp=tree.overlap(body);sp=np.array(tree.overlap(tree),dtype=int).reshape(-1,2);sp=sp[sp[:,0]<sp[:,1]];sp=sp[~(self.top[sp[:,0],:,None]==self.top[sp[:,1],None,:]).any(axis=(1,2))]
        return np.unique(self.layers.ids[self.st[np.unique([i for i,j in cp]+sp.ravel().tolist()) if (cp or len(sp)) else np.empty(0,int)]])
    def relax(self,x,body,iters=12):
        lay=self.layers;u,v,w=self.u,self.v,self.w;metric,energy=self.measure(x);x=x.astype(float)
        for it in range(iters):
            mid=lay.mid(x);vec=mid[v]-mid[u];length=np.maximum(1.e-12,np.linalg.norm(vec,axis=1))
            off=(np.clip(length,self.length*.91,self.length*1.10)/length-1)[:,None]*vec
            rhs=self.collect(-w[:,None]*off,w[:,None]*off)
            # Contact normals leave tangential cloth motion available to redistribute strain.
            closest=[body.find_nearest(Vector(point)) for point in mid]
            n=np.array([normal[:] for _,normal,_,_ in closest]);ds=np.array([dist for _,_,_,dist in closest])
            contact_penalty=12*self.diag*np.clip(1-ds/.009,0,1)**2
            anchor=.012*self.diag+.002
            def mv(d):
                grad=w[:,None]*(d[v]-d[u])
                return self.collect(-grad,grad)+anchor[:,None]*d+(contact_penalty*np.einsum('ij,ij->i',n,d))[:,None]*n
            delta=np.zeros_like(mid);res=rhs.copy();diag=(self.diag+anchor)[:,None]+contact_penalty[:,None]*n*n
            z=res/diag;direction=z.copy();rz=np.sum(res*z)
            for _ in range(36):
                Ad=mv(direction);alpha=rz/max(np.sum(direction*Ad),1.e-20);delta+=alpha*direction;res-=alpha*Ad;z=res/diag;new=np.sum(z*res)
                if new<1.e-13:break
                direction=z+new/max(rz,1.e-20)*direction;rz=new
            scale=np.minimum(1,.007/np.maximum(np.linalg.norm(delta,axis=1),1e-10))
            for _ in range(48):
                step=scale[:,None]*delta
                trial=x+step[lay.ids]
                # Recover lining thickness with paired motion about the present central surface.
                offset=x[lay.pairs[:,1]]-x[lay.pairs[:,0]];mag=np.linalg.norm(offset,axis=1)
                corr=offset*(np.clip(lay.thick/np.maximum(mag,1.e-8),.8,1.2)-1)[:,None]
                trial+=lay.sign*(scale[:,None]*corr)[lay.ids];hit=self.overlaps(trial,body)
                if not len(hit):
                    m,en=self.measure(trial)
                    if en<energy and m<=metric+.001: x=trial;metric=m;energy=en;break
                    scale*=.5
                else:
                    factors=np.ones(len(scale));np.minimum.at(factors,self.neighbors[hit].ravel(),self.fade[hit].ravel());scale*=factors
            else:break
        return x
