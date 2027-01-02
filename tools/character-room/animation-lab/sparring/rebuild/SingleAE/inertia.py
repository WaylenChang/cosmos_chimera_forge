"""Horizontal-axis angular momentum proxy in the translating body frame."""
import numpy as np
from base_ae import matrix
def sampled(p,it):
    # Same segment and mounted-mass estimates as the transfer ledger.
    masses={1:10.,2:6.,3:9.,4:5.,6:4.6}
    for i in (7,30):
        for j,m in enumerate([3.,4.5,2.7,.7,.5,1.1,1.25,.75]):masses[i+j]=m
    m=np.array([*masses.values(),.34,.34])
    pos=np.stack([*[p[:,i] for i in masses],*[v[:,:3]+.17*matrix(v[:,3:7])[:,:,1] for v in it.values()]],1)[:,:,1:]
    pos-=np.average(pos,axis=1,weights=m)[:,None]
    center=(pos[1:]+pos[:-1])/2
    I=(center**2).sum(2)@m
    v=np.diff(pos,axis=0)*120
    L=(center[:,:,0]*v[:,:,1]-center[:,:,1]*v[:,:,0])@m
    return I,L
def observe():
    from base_ae import capture,get,name,AE
    from report import csvout
    s='dual';capture(s);out=[]
    for b in ('AD','AE'):
        _,p,q,it,c=get('B',name(s,b),'atk_flurry_loop')
        I,L=sampled(p,it)
        phase=np.degrees(np.unwrap(np.arctan2(q[:,4,2,2],q[:,4,1,2])))
        speed=np.diff(phase)*120
        print(b,'range I, L, relative SD, speed/inertia corr',I.min(),I.max(),L.min(),L.max(),L.std()/L.mean(),np.corrcoef(speed,I)[0,1])
        for i in range(len(L)):
            out.append(dict(bank=b,tick=i,estimatedI=I[i],estimatedL=L[i],chestDPS=speed[i]))
    csvout('inertia.csv',out)
if __name__=='__main__':observe()
