"""Find adjacent faces where fixed outer geometry limits projected gauge."""
from audit209 import read,lengths,room
import numpy as np
import json


def adjacent(ids):
    # Pair coincident sewn rows by index, retaining each side's own gauge.
    edges={}
    pairs=[]
    triangles=[]
    for f,pieces in enumerate(ids):
        for part in pieces:
            for tri in np.asarray(part).reshape(-1,3):
                if max(tri)>=2337:
                    continue
                keys=[int(i if i<57 or i>=2280 else i+2337*f) for i in tri]
                for a,b in [(0,1),(1,2),(2,0)]:
                    key=tuple(sorted((keys[a],keys[b])))
                    record=(len(triangles),a,b)
                    if key in edges:
                        prev=edges.pop(key)
                        pairs.append((prev,record))
                    else:
                        edges[key]=record
                triangles.append(tri+2337*f)
    return np.asarray(triangles),np.asarray(pairs)


def bound(folder):
    names,p,d,ids=read(folder)
    report={}
    for f in [0,2]:
        tri,pairs=adjacent(ids[f:f+2])
        x=p[:,f:f+2].reshape(len(names),-1,3)[:,tri]
        gauge=lengths(d[:,f:f+2].reshape(len(names),-1,3)[:,tri])
        a,b,c=np.moveaxis(x,2,0)
        n=np.cross(b-a,c-a)
        n/=lengths(n)[...,None]
        i,j,k=pairs.transpose(2,0,1)
        if not np.all(tri[i,j][:,0]%2337==tri[i,k][:,1]%2337) or not np.all(tri[i,k][:,0]%2337==tri[i,j][:,1]%2337):
            raise ValueError("Edge order mismatch")
        dot=(n[:,i[:,0]]*n[:,i[:,1]]).sum(axis=2).clip(-1,1)
        # The maximum possible sum of the two normalized projections is
        # bounded by adding independent maxima per incident vertex.
        weights=gauge/gauge.sum(axis=-1,keepdims=True)
        shared=weights[:,i,j]+weights[:,i,k]
        cap=2-shared.sum(axis=-1)
        for s,t in [(j[:,0],k[:,1]),(k[:,0],j[:,1])]:
            u=weights[:,i[:,0],s]
            v=weights[:,i[:,1],t]
            cap+=np.sqrt(np.maximum(0,u*u+v*v+2*dot*u*v))
        for idx,name in enumerate(names):
            row=report.setdefault(name,[])
            mask=cap[idx]<1-1e-5
            seam=i[:,0]//4480!=i[:,1]//4480
            row.append(dict(over120=int((dot[idx]<-.5).sum()),impossible=int(mask.sum()),
                            seam=int((mask&seam).sum()),worst=float(np.degrees(np.arccos(dot[idx].min())))))
    return report


if __name__=='__main__':
    data=bound(room)
    for name,rows in data.items():
        print(name,*(sum(r[k] for r in rows) for k in ('over120','impossible','seam')))
    (room/'folds.json').write_text(json.dumps(data,indent=2))
