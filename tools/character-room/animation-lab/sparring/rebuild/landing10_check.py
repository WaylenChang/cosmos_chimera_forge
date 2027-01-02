"""Independent R9/R10 comparison on a frozen material-point mask and on actual contact."""
from landing10 import *
from functools import lru_cache
def read10(k,mid):
    return sample_glb(*get('B',SLOT10,k),mid)
@lru_cache(None)
def motion10(k):
    t,p,q,o,m,e=read10(role(k),False)
    return p[:,1],q,o,m

def inspect10():
    data={};worst=0
    keys=[role(k) for k in actors]+[link8(l,r) for l in exits for r in entries]
    for k in keys:
        t,p,q,o,m,e=read10(k,False)
        x=motion9(k);meta=get('B',SLOT9,k)[4]
        z=p[:,1],q,o,m
        assert e['frames']==meta['frames'] and e['duration']==meta['duration']
        row=data[k]=screen9(x,z)
        if e.get('combo') or 'landing' in e:
            def midpoint(reader):
                ts,ps,qs,os,ms,_=reader(k,True)
                return ps[:,1],qs,os,ms
            dense=screen9(midpoint(read9),midpoint(read10))
            row['interpolated']={j:dense[j] for j in ['parent','fixed','contact']}
            if 'landing' in e:
                assert max(dense['contact']['peak'])<.5
                assert sum(dense['contact']['mm'])<sum(dense['parent']['mm'])
        if e.get('combo'):
            l,r=e['attack'],e['target']
            a,b=e['depart'],e['resume']
            for v,c,d in zip(z,part(motion10(l),slice(a,a+2)),part(move(motion10(r),e['delta']),slice(b-1,b+1))):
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
            assert meta['event'].get('tick')==e['event'].get('tick')
            if 'landing' in e:
                marks=e['landing']
                a,b,d=[marks[j] for j in ['push','touch','absorb']]
                _,vs,hgt=support(z)
                assert hgt[a].max()<.012 and hgt[a+1:b].min()>.012 and hgt[b].min()<.012
                angles=np.array([section(unit(p[:,j+1]-p[:,j]),unit(p[:,j+2]-p[:,j+1])) for j in [7,30]]).T
                row['landing']=dict(ticks=[a,b,d],kneeDeg=angles[[b,d]].round(2).tolist(),
                    pelvisMm=(1000*p[[b,d],1,1]).round(2).tolist(),bothDown=int(b+np.argmax(hgt[b:].max(1)<.012)))
                if k==role('atk_jump'):
                    # Check the complete recovery after the optional combo departure.
                    axis=(p[:,9]-p[:,32])*Z
                    share=dot(mass9(z,p)-p[:,32],axis)/dot(axis,axis)
                    takeoffs=[int(np.flatnonzero(hgt[d:,j]>.012)[0]+d) for j in [0,1]]
                    assert takeoffs[0]<takeoffs[1] and share[takeoffs[0]-1]<.5<share[takeoffs[1]-1]
                    assert np.all(hgt[d:].min(axis=1)<.012)
                    row['recovery']=dict(lift=takeoffs,leftShare=share[np.array(takeoffs)-1].round(3).tolist())
                assert np.all(angles[d]>angles[b]) and p[b,1,1]>p[d,1,1]
        if e.get('combo') and (not row['weight'][0]<.5<row['weight'][1] or row['doubleMm']>12):
            print('Balance',k,row['weight'],row['doubleMm'],flush=True)
        result=audit(k,True,read10)
        row.update(samples=result['samples'],grip=result['gripMm'],floorMm=result['floorMm'],bodyMm=result['bodyMm'],edge=result['edgeDeg'],contacts=result['contacts'],limbs=self_contact(k,True,read10))
        if row['contacts'] or row['limbs'] or min(row['floorMm'],row['bodyMm'])<0 or max(row['grip'])>1.5 or (row['edge'] or 0)>3:
            print('Review',k,list(row['contacts']),list(row['limbs']),row['floorMm'],row['bodyMm'],row['grip'],row['edge'],flush=True)
        if len(data)%17==0:print(len(data),'of',len(keys),flush=True)
    for l in ('atk_whirlwind_start','atk_whirlwind_loop'):
        for r in ('atk_whirlwind_loop','atk_whirlwind_finish'):
            a,b=motion10(l),motion10(r)
            for v,w in zip(a,move(b,a[0][-1]*Z)):
                worst=max(worst,float(abs(v[-1]-w[0]).max()))
    print('seam',worst,'samples',sum(x['samples'] for x in data.values()))
    (WORK/'r10-validation.json').write_text(json.dumps(dict(sha256=sha(DEST10),parent=PARENT10,seam=worst,clips=data),indent=1))
    assert worst<1e-5
    assert all(max(v['grip'])<=1.5 and (v['edge'] or 0)<=3 for v in data.values())
    assert all(v['doubleMm']<=12 and v['weight'][0]<.5<v['weight'][1] for v in data.values() if 'weight' in v)
    assert all(sum(v['contact']['mm'])<sum(v['parent']['mm']) for v in data.values() if 'landing' in v)
    assert not any(row['contacts'] or row['limbs'] or min(row['floorMm'],row['bodyMm'])<0 for row in data.values())
if __name__=='__main__':inspect10()



