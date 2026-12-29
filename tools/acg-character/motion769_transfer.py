"""Confirm the equipment transfer clock and the state boundaries on exported samples."""
from motion769_body import *
from motion434_screen import fk
def run():
    _,doc,arr=read(SRC)
    report={}
    audit=json.loads((OUT/'audit.json').read_bytes())
    cases=[]
    for clip in (DRAW,STOW):
        path=OUT/'body'/(clip+'_69.npz')
        q=dict(np.load(path));small=dict(np.load(OUT/'body'/(clip+'_18.npz')))
        cases.append(q)
        for k,v in q.items():
            assert np.array_equal(v[::4] if len(v)==69 else v,small[k])
        n=len(q['time'])
        closed=q['closed'].astype(bool)
        expected=(np.arange(n)>=24 if clip==DRAW else np.arange(n)<=44)
        assert np.array_equal(expected,closed)
        m,d=fk(doc,arr,q)
        knife=m['RightHand']@q['mount']
        drift=np.linalg.norm(knife[closed,:3,3]-q['origin'][closed],axis=1)
        relative=np.einsum('nji,nj->ni',q['left_rotation'],q['origin']-q['left_origin'])
        a,b=(24,44) if clip==DRAW else (44,20)
        window=slice(min(a,b),max(a,b)+1)
        assert abs(relative[window][:,[0,2]]).max()<1e-7
        assert np.linalg.norm(relative[a])<1e-7 and abs(relative[b,1]+DRAW_DISTANCE)<1e-7
        assert abs(q['rotation'][window]-q['left_rotation'][window]).max()<1e-7
        assert not audit[clip]['hits']
        gaps=np.array([[z['dagger'][s+'Distal']for s in h.DIGITS]for z in audit[clip]['clearance_mm']])[closed]
        report[clip]=dict(sha256=sha256(path.read_bytes()).hexdigest(),seat30=a//4,clear30=b//4,
            span_s=float(q['time'][-1]),hand_to_knife_mm=1000*float(drift.max()),
            offsets_m=relative[window,1].tolist(),
            min_floor_mm=min(audit[clip]['min_y'])*1e3,max_floor_mm=max(audit[clip]['min_y'])*1e3,
            gap_when_held_mm={s:[float(x.min()),float(x.max())]for x,s in zip(gaps.T,h.DIGITS)})
    a,b=cases
    err={k:float(abs(a[k][[0,-1]]-b[k][[-1,0]]).max())for k in a if len(a[k])==69 and k!='time'}
    for k in err:
        if a[k].shape==(69,4):
            # Antipodal quaternions encode the same rotation.
            l,r=a[k][[0,-1]],b[k][[-1,0]]
            err[k]=float(np.minimum(abs(l-r).max(1),abs(l+r).max(1)).max())
    report['state_max_difference']=max(err.values())
    assert max(err.values())<1e-6,err
    print(report)
    (OUT/'transfer.json').write_text(json.dumps(report,indent=1))
if __name__=='__main__':run()
