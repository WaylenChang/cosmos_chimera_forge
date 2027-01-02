"""Independent R8/R9 comparison on a frozen material-point mask and on actual contact."""
from stance9 import *
from functools import lru_cache
def read9(k,mid):
    return sample_glb(*get('B',SLOT9,k),mid)
@lru_cache(None)
def motion9(k):
    t,p,q,o,m,e=read9(role(k),False)
    return p[:,1],q,o,m

def screen9(x,z):
    p,v,y=support(x);g,w,h=support(z)
    masks=[np.maximum(a[:-1],a[1:])<.012 for a in (y,h)]
    orig,now=masks
    # Index material on the original shoe, and measure that very vertex on both meshes.
    ids=[a[:-1,:,1].argmin(1) for a in v]
    def distances(vs,mask,index):
        d=np.array([norm(slips(s,i)) for s,i in zip(vs,index)]).T*mask*1000
        return dict(mm=d.sum(0).round(4).tolist(),peak=d.max(0).round(4).tolist())
    return dict(parent=distances(v,orig,ids),fixed=distances(w,orig,ids),contact=distances(w,now,[None,None]),
                lost=(orig&~now).sum(0).tolist(),added=(now&~orig).sum(0).tolist(),
                maxHeightMm=float(h.min(1).max()*1000),bladeRotation=float(abs(z[3]-x[3]).max()))

def inspect9():
    data={};worst=0
    keys=[role(k) for k in atks]+[link8(l,r) for l in exits for r in entries]
    for k in keys:
        t,p,q,o,m,e=read9(k,False)
        x,meta=readpose(k)
        z=p[:,1],q,o,m
        assert e['frames']==meta['frames'] and e['duration']==meta['duration']
        row=data[k]=screen9(x,z)
        if e.get('combo'):
            l,r=e['attack'],e['target']
            a,b=e['depart'],e['resume']
            for v,c,d in zip(z,part(motion9(l),slice(a,a+2)),part(move(motion9(r),e['delta']),slice(b-1,b+1))):
                worst=max(worst,float(abs(v[:2]-c).max()),float(abs(v[-2:]-d).max()))
            p,vs,y=support(z);i=e['swingFirst'];j=41-i
            # Both feet should already be down when the load passes to the new support.
            f=phase(len(t));overlap=(f>=.46)&(f<=.53)
            row['doubleMm']=float(y[overlap].max()*1000)
            balance=mass9(z,p)
            axis=(p[:,i]-p[:,j])*Z
            load=dot(balance-p[:,j],axis)/np.maximum(.00001,dot(axis,axis))
            row['weight']=[round(float(np.mean(load[(f>=a)&(f<=b)])),4) for a,b in [(.38,.425),(.54,.57)]]
            row['loadShift']=round(row['weight'][1]-row['weight'][0],4)
            row['stancePath']=e['stancePath']
            row['supportMm']=[]
            for foot,start,end in [(j,.13,.43),(i,.55,.85)]:
                v=vs[feet.index(foot)]
                frame=np.flatnonzero((f>=start)&(f<=end))
                point=v[frame[0],:,1].argmin()
                row['supportMm'].append(round(float(max(norm((v[frame,point]-v[frame[0],point])*Z))*1000),4))
        else:
            assert meta['event']['tick']==e['event']['tick']
        result=audit(k,True,read9)
        row.update(samples=result['samples'],grip=result['gripMm'],floorMm=result['floorMm'],bodyMm=result['bodyMm'],edge=result['edgeDeg'],contacts=result['contacts'],limbs=self_contact(k,True,read9))
        if row['contacts'] or row['limbs'] or min(row['floorMm'],row['bodyMm'])<0 or max(row['grip'])>1.5 or (row['edge'] or 0)>3:
            print('Review',k,list(row['contacts']),list(row['limbs']),row['floorMm'],row['bodyMm'],row['grip'],row['edge'],flush=True)
        if len(data)%17==0:print(len(data),'of',len(keys),flush=True)
    for l in ('atk_whirlwind_start','atk_whirlwind_loop'):
        for r in ('atk_whirlwind_loop','atk_whirlwind_finish'):
            a,b=motion9(l),motion9(r)
            for v,w in zip(a,move(b,a[0][-1]*Z)):
                worst=max(worst,float(abs(v[-1]-w[0]).max()))
    print('seam',worst,'samples',sum(x['samples'] for x in data.values()))
    (WORK/'r9-validation.json').write_text(json.dumps(dict(sha256=sha(DEST9),parent=PARENT9,seam=worst,clips=data),indent=1))
    assert worst<1e-5
    assert not any(row['contacts'] or row['limbs'] or min(row['floorMm'],row['bodyMm'])<0 for row in data.values())
if __name__=='__main__':inspect9()

