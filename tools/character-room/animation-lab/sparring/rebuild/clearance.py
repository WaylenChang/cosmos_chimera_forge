from mount import *
from readback import get
def selfcheck(version,i,role):
    f=families[i]
    t,p,q,it,m=get(version,actors[i]['stem'],role)
    center=p[:,6]+mul(q[:,6],[0,.099,.006])
    metrics={};worst=('none',999,0)
    for k,v in it.items():
        if k.startswith('line'):continue
        vertices=floats(PROPS[k]['vertices']).reshape(-1,3)
        local=mul(matrix(v[:,3:7]).transpose(0,2,1),center-v[:,:3])
        ds=np.linalg.norm((vertices[None]*v[:,None,7:10]-local[:,None])*[1,.84,1],axis=-1)
        ix,j=np.unravel_index(ds.argmin(),ds.shape)
        if ds[ix,j]<worst[1]:worst=(k,float(ds[ix,j]),int(ix))
    return worst
if __name__=='__main__':
    for ver in ['A','B']:
        print(ver)
        for i,a in enumerate(actors):
            hits=[]
            for role in ids:
                key,d,j=selfcheck(ver,i,role)
                if d<.078:hits.append(role+':'+str(round(d,3))+':'+str(j))
            if hits:print(i,a['stem'],','.join(hits))

