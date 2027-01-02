from tune import *
from audit_ae import evaluate
for k in ['start','loop','finish','']:
    slot='atk_flurry'+('_'+k if k else '')
    t,h,q,it,c=bake_action(s,slot)
    row,_=evaluate(np.column_stack([h,quat(unpack_q(q)).reshape(len(h),-1),*it.values()]),list(it),'AE',c)
    p=fk(q,h);J=1000*norm(np.diff(p[:,[13,14,36,37]],n=3,axis=0))
    print(k,performance(slot).round(4),round(row['slide'],2),round(row['grip'],2),[(i+1,round(float(x),2)) for i,x in enumerate(J.max(1)) if x>13])
