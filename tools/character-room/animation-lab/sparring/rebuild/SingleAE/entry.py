"""Evaluate the effect of changing when the free knee starts collecting."""
from tune import *
from audit_ae import evaluate
slot='atk_flurry_start'
f=wheel_ae.wheel
src=Path(wheel_ae.__file__).read_text(encoding='utf-8-sig')
for k in [48,49,50,51]:
    exec(src[src.index('def wheel('):].replace('(x-49)/19','(x-%d)/%d'%(k,68-k)),wheel_ae.__dict__)
    t,h,q,it,c=bake_action(s,slot)
    p=fk(q,h)
    a,l=sampled(p,it)
    row,_=evaluate(np.column_stack([h,quat(unpack_q(q)).reshape(len(h),-1),*it.values()]),list(it),'AE',c)
    print(k,np.round(np.r_[performance(slot)[:2],l[40:68].min(),row['grip'],norm(np.diff(p[53:74,[13,14,36,37]],axis=0,n=3)).max()*1000,norm(np.diff(p[40:74,[9,32]],axis=0,n=3)).max()*1000,row['jerk']],3))
wheel_ae.wheel=f
