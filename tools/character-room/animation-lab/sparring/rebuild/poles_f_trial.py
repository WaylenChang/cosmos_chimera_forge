from poles_f import *
from poles_e_check import movement
def check(stem,keys):
    w,parts=setup(stem);links,_=template(w);configure(w)
    keep=set(keys)|set(PORTS.values())
    if 'atk_whirlwind' in keys:keep.update('atk_whirlwind_start atk_whirlwind_finish atk_whirlwind_loop'.split())
    ids={e['entry'][0] for k,e in w.templates.items() if k in keep and 'entry' in e}
    w.templates={k:e for k,e in w.templates.items() if k in keep or e['id'] in ids}
    a,b=public(w,True)
    def checkpose(k,z):
        h,q,o,m=z;p=points(z)
        c=contacts(parts,p,q,o,m)
        wrist=max(section(unit(p[:,j]-p[:,j-1]),s*q[:,j,:,0]).max() for j,s in HANDS)
        print(stem,k,round(min(w.floor(z))*1e3,1),{i:[min(v),max(v)] for i,v in c.items() if len(v)},'wrist',round(wrist,1),'elbow',round(movement(z,w,1)['native'][-1],1),flush=True)
    for k in keys:checkpose(k,a[k])
    if stem=='staff_2h':
        e=links['link_dash__whirlwind']
        checkpose('link',connect(w,e,a,b,{w.slot(k):k for k in a})[0])

if __name__=='__main__':
    for s,keys in [('staff_2h','atk_dash atk_whirlwind'),('scythe','atk_reap adv_roll_right atk_roll_backward atk_jump'),('banner_2h','adv_roll_backward adv_roll_right atk_sweep_l'),('spear_2h','adv_roll_right atk_whirlwind_loop')]:
        check(s,keys.split())