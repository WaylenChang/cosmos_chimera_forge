from stance import *
for s in STEMS:
    capture(s)
    slot='atk_spin' if s=='dual' else 'atk_charged_spin'
    t,h,q,it,c=load_ac(s,slot);p=fk(q,h)
    v=q.copy();turns(s,v,h,it,c)
    b=fk(v,h)
    print(s, np.round([sum(placed(a,h,j)[0]*1000 for j in [9,32]) for a in [q,v]],4),
          np.round(norm(p[:,[8,9,31,32]]-b[:,[8,9,31,32]]).max(0)*1000,1),
          np.minimum(*[shoes(b,v,j)[0] for j in (9,32)]).max())
