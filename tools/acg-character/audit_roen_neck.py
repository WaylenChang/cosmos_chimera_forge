"""Roen fitting audit. Sample garment vertices against the neutral face rings."""
import json
import hashlib
import numpy as np
from build_static_fitting import read,art,PROFILES
from scipy.interpolate import RegularGridInterpolator

def audit(folder):
    g,b=read(folder/'roen.glb')
    def get(i):
        a=g['accessors'][i]
        n=int(a['type'][-1])
        return np.frombuffer(b,{5126:'<f4',5123:'<u2'}[a['componentType']],a['count']*n,
            g['bufferViews'][a['bufferView']]['byteOffset']).reshape(-1,n)
    names=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    clips=json.loads((folder/'roen-motion.json').read_bytes())
    mats=np.fromfile(folder/'roen-motion.bin','<f4').reshape(sum(c[1] for c in clips),-1)[:,:-6].reshape(-1,len(names),4,4)
    inv=np.linalg.inv(mats[:,names.index('Head')])
    groups={}
    for n in g['nodes']:
        if 'mesh' not in n:continue
        a=g['meshes'][n['mesh']]['primitives'][0]['attributes']
        p=get(a['POSITION'])*1000
        name=n['name'].split('.')[0]
        if name.startswith('Porcelain'):
            face=p
            assert np.all(get(a['JOINTS_0'])[:,0]==names.index('Head'))
        if name=='Fitting surface':skin=p
        if name not in ['Monitor','Headband','Hood','Hood binding','Collar','Jersey']:continue
        mask=p[:,1]>1300
        groups.setdefault(name,[]).append((p[mask],get(a['JOINTS_0'])[mask],get(a['WEIGHTS_0'])[mask]))
    heights,counts=np.unique(face[:,1],return_counts=True)
    rings=face.reshape(-1,counts.min(),3)
    rings=rings[np.unique(rings[:,0,1],return_index=True)[1]]
    z0=(rings[:,:,2].max(1)+rings[:,:,2].min(1))*.5
    theta=np.linspace(-np.pi,np.pi,361)
    radii=[]
    for ring,z in zip(rings,z0):
        x=ring[:,0]
        dz=ring[:,2]-z
        radii.append(np.interp(theta,np.arctan2(dz,x),np.hypot(x,dz),period=2*np.pi))
    radius=RegularGridInterpolator((heights,theta),np.array(radii))
    intervals=np.cumsum([0]+[c[1] for c in clips])
    assert [c[0] for c in clips]==[a['name'] for a in g['animations']]
    out=dict(sha256=hashlib.sha256((folder/'roen.glb').read_bytes()).hexdigest(),
             actions=len(clips),frames=len(mats),shoulderMm={},gear={})
    for x in (85,105,125):
        mask=(abs(skin[:,0]-x)<2)&(skin[:,1]<PROFILES['roen'][1]*1000+95)&(abs(skin[:,2])<42)
        out['shoulderMm'][x]=round(float(heights[0]-skin[mask,1].max()),2)
    transforms=mats@inv[:,None,:,:]
    transforms[:,:,3,:3]*=1000
    for name,items in groups.items():
        p,j,w=[np.concatenate(v) for v in zip(*items)]
        hits=np.zeros(len(mats))
        for first in range(0,len(mats),48):
            end=min(len(mats),first+48)
            posed=np.zeros((end-first,len(p),3),'f')
            for k in range(4):
                for i in np.unique(j[:,k][w[:,k]>0]):
                    ix=(j[:,k]==i)&(w[:,k]>0)
                    t=transforms[first:end,i]
                    posed[:,ix]+=((p[ix]@t[:,:3,:3])+t[:,None,3,:3])*w[ix,k,None]
            x,y,z=posed.transpose(2,0,1)
            mask=(y>heights[0])&(y<heights[-1])&(abs(x)<100)&(abs(z)<120)
            y=y[mask]
            if not y.size:continue
            dz=z[mask]-np.interp(y,heights,z0)
            radial=radius((y,np.arctan2(dz,x[mask])))-np.hypot(x[mask],dz)
            np.maximum.at(hits[first:end],np.nonzero(mask)[0],np.minimum(radial,y-heights[0]))
        idx=hits.argmax()
        clip=np.searchsorted(intervals,idx,side='right')-1
        out['gear'][name]=dict(framesOver1mm=int((hits>1).sum()),peakRadialMm=round(float(hits[idx]),2),
            worst=clips[clip][0] if hits[idx]>0 else None,seconds=round(min(float(idx-intervals[clip])/12,clips[clip][2]),3) if hits[idx]>0 else None)
    return out

if __name__=='__main__':
    results={}
    for key,folder in [('prior',art/'pre-roen-neck/fitting'),('current',art/'fitting')]:
        results[key]=audit(folder)
        print(key,results[key],flush=True)
    (art/'fitting/roen-neck-fit.json').write_text(json.dumps(results,indent=2))
