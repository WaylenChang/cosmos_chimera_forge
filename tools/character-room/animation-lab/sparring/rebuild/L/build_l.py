"""Make a sibling of the exact finished K, restricting edits to six public clips."""
from motion_l import *
from writer_l import binary_patch

def refine(w,x,e):
    r=e['route']
    if w.family=='hammer':
        if r=='atk_roll_left':
            z=carry(x,95,104,.25)
            z=swivel(z,37,111,.43,10)
            # Brake neither the last acceleration interval nor the hammer head.
            return carry(z,201,205,.26)
        if r=='atk_jump_left':return wrist(x,14,187,201,6.425)
    if w.family=='axe' and r in ('atk_front','atk_melee_burst'):
        return distribute(x,14,179,199,9.95)
    if w.sword:
        # First blade intersection is at 58.5 in the default duel. Settle
        # the loaded reversal before contact and keep the response exact.
        if r=='def_parry':return carry(x,42,54,18.,weight=.65)
        if r=='atk_roll_backward':return carry(x,20,32,.55,weight=.5)
    return x

def build(stem):
    w=config(stem);locks=ports(w);changes={};log={}
    for k in w.arms:
        x,e=read(w,k)
        z=refine(w,x,e)
        if z is x:continue
        edited=np.logical_or.reduce([np.max(abs(u-v).reshape(size(x),-1),axis=1)>1e-10 for u,v in zip(x,z)])
        assert not np.any(edited&locks[k]),k
        for t in beats(e):assert not edited[max(t-3,0):t+4].any()
        assert np.array_equal(x[0],z[0]) and np.array_equal(x[1][:,7:11],z[1][:,7:11])
        a=w.parent[k];b,_=measure(w,z,e)
        print(k,[(metric,round(a[metric],4),round(b[metric],4)) for metric in
                 ('armJerkMm','velocity','tipStep','halfGripMm','step','elbow','floorMm','crossings')],flush=True)
        assert b['crossings']==0 and b['floorMm']>0
        assert b['armJerkMm']<=a['armJerkMm']+.001 and b['step']<a['step']+.001
        if 'angle' in a:
            assert abs(a['angle']-b['angle'])<1.e-6
            assert a['velocityAt']==b['velocityAt']
        changes[k]=(x,z)
        log[k]=dict(edited=np.flatnonzero(edited).tolist(),maxTipMm=norm(w.tip(x)-w.tip(z)).max()*1000)
    assert len(changes)==(2 if w.family in ('hammer','axe','sword') else 0)
    w.tags['directionL']=dict(parent=w.name,description='Forearm rotation, elbow plane, pre-contact acceleration and parry preparation.',changed=list(changes))
    dump(ROOT_L/(stem+'-solve.json'),log)
    binary_patch(w,changes)

if __name__=='__main__':build(sys.argv[1])
