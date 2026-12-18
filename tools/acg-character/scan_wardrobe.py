"""Sample garment edge stretch and actual edge/triangle crossings in baked viewer poses."""
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.spatial import cKDTree
from build_static_fitting import art, read, PROFILES

root = art/'fitting'
layers = ['skin','inner','middle','outer','bottoms','hands','footwear','pack','hat','ear','studio_frames']


def scan(args):
    role, tag = args
    glb = root/(role+'.glb')
    g,b = read(glb)
    ledger = json.loads((root/(role+'-motion.json')).read_bytes())
    assert [a[0] for a in ledger] == [a['name'] for a in g['animations']]
    frames = np.fromfile(root/(role+'-motion.bin'),'<f4').reshape(sum(x[1] for x in ledger),-1)
    joints=len(g["skins"][0]["joints"])
    assert frames.shape[1]==16*joints+6 and np.isfinite(frames).all()

    def get(i):
        a=g['accessors'][i]
        v=g['bufferViews'][a['bufferView']]
        size={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(b,{5126:'<f4',5121:'B',5123:'<u2',5125:'<u4'}[a['componentType']],
            a['count']*size,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,size)

    # A fixed sample per piece keeps small trim in the audit.
    buf=[]
    for n in g['nodes']:
        m=n.get('extras',{})
        layer=m.get('wardrobeSlot')
        if m.get('fittingOnlyLayer')=='body':
            layer='skin'
            variants=[n['mesh']]
        elif layer:
            variants=m['wardrobeMeshes']
        else:
            continue
        for style,mi in enumerate(variants):
            p=g['meshes'][mi]['primitives'][0]
            f=get(p['indices']).reshape(-1,3)
            take=6000 if layer=='skin' else min(110,max(2,len(f)//28))
            f=f[np.linspace(0,len(f)-1,take,dtype=int)]
            attr=p['attributes']
            xyz=get(attr['POSITION'])[f]
            side=m.get('drapeSide')
            fall=get(p['targets'][0]['POSITION'])[f,0] if side else np.zeros(f.shape,'f')
            buf.append((xyz,get(attr['JOINTS_0'])[f],get(attr['WEIGHTS_0'])[f],fall,
                        layers.index(layer),style,n['name'],0 if side=='L' else 1))
    xyz,j,w,fall=[np.concatenate(t) for t in list(zip(*buf))[:4]]
    layer,style,name,side=[np.repeat([v[i] for v in buf],[len(v[0]) for v in buf]) for i in range(4,8)]
    # Test the longest edge per sampled garment triangle.
    ids=np.where(layer>0)[0]
    e=np.linalg.norm(xyz-np.roll(xyz,-1,axis=1),axis=2)
    start=e[ids].argmax(1)
    valid=e[ids,start]>.002
    ids,start=ids[valid],start[valid]
    length=e[ids,start]
    probes=np.where(np.arange(len(ids))%4==0)[0]
    j=j.astype(int)
    rows=[]
    offset=0
    for clip,count,duration in ledger:
        peaks=np.zeros((2,len(layers)),float)
        worst={}
        hits={}
        for fi in range(count):
            frame=frames[offset+fi]
            mats=frame[:joints*16].reshape(joints,4,4)[:,:,:3]
            coords=xyz+fall[:,:,None]*frame[-6:].reshape(2,3)[side,None,:]
            posed=np.zeros_like(coords)
            for k in range(4):
                mask=w[:,:,k]>0
                mat=mats[j[:,:,k][mask]]
                posed[mask]+=w[:,:,k][mask,None]*(np.einsum('ij,ijk->ik',coords[mask],mat[:,:3])+mat[:,3])
            a=posed[ids,start]
            direction=posed[ids,(start+1)%3]-a
            stretch=np.linalg.norm(direction,axis=1)/length
            for s in range(2):
                np.maximum.at(peaks[s],layer[ids],np.where(style[ids]==s,stretch,0))
            high=stretch.argmax()
            if stretch[high]>worst.get('ratio',0):
                worst=dict(ratio=float(stretch[high]),piece=str(name[ids[high]]),time=min(fi/12,duration),style=int(style[ids[high]]))
            # Nearby triangle centroids are candidates only. Confirm each hit with a segment test.
            sel=probes
            point=a[sel]
            vec=direction[sel]
            tree=cKDTree(posed.mean(axis=1))
            _,near=tree.query(point+vec*.5,k=12,distance_upper_bound=.045)
            src,dst=np.where(near<len(posed))
            target=near[src,dst]
            orig=ids[sel[src]]
            valid=(layer[orig]!=layer[target])&((style[orig]==style[target])|(layer[target]==0))
            src,target,orig=src[valid],target[valid],orig[valid]
            q,r,t=posed[target].transpose(1,0,2)
            ab,ac=r-q,t-q
            h=np.cross(vec[src],ac)
            dot=lambda a,b:np.einsum('ij,ij->i',a,b)
            det=dot(ab,h)
            inv=np.divide(1,det,out=np.zeros_like(det),where=abs(det)>1e-12)
            d=point[src]-q
            u=dot(d,h)*inv
            cross=np.cross(d,ab)
            v=dot(vec[src],cross)*inv
            frac=dot(ac,cross)*inv
            ok=(u>0)&(v>0)&(u+v<1)&(frac>.001)&(frac<.999)
            for x,y in zip(orig[ok],target[ok]):
                key=f'{style[x]}:{layers[layer[x]]}/{layers[layer[y]]}'
                entry=hits.setdefault(key,[0,0,str(name[x]),str(name[y])])
                if not entry[0]:entry[1]=min(fi/12,duration)
                entry[0]+=1
        offset+=count
        rows.append(dict(clip=clip,frames=count,peak=peaks.round(3).tolist(),worst=worst,hits=hits))
        if len(rows)%20==0:print(role,len(rows),flush=True)
    out=dict(sha256=hashlib.sha256(glb.read_bytes()).hexdigest(),layers=layers,edges=len(ids),triangles=len(layer),clips=rows)
    (root/(role+'-'+tag+'.json')).write_text(json.dumps(out,separators=(',',':')),encoding='utf8')
    return role,offset


if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        print(list(pool.map(scan,[(role,sys.argv[1]) for role in PROFILES])))
