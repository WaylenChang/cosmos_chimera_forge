from tune import *
from audit_ad import evaluate
for k in ('start','finish'):
 slot='atk_flurry_'+k
 t,h,q,it,c=bake_action(s,slot);p=fk(q,h);m=barycenter(p,it);I,L=sampled(p,it)
 v=np.diff(m,axis=0)*120
 r,_=evaluate(np.column_stack([h,quat(unpack_q(q)).reshape(len(h),-1),*it.values()]),list(it),'AD',c)
 print(slot,performance(slot).round(4),[round(r[key],3) for key in ['jerk','grip','slide','floorMM','cross','lost']])
 print('L',L[36:69:2].round(1),'vel',np.round(v[37:49,1:],2))
