from study import *
def test(stem):
    w,parts=setup(stem);links,contract=template(w)
    w.palm=palm;w.landing=landing;w.finish=finish;w.unwind=unwind;w.reroute=reroute
    shots,raw=public(w,True)
    roles={w.slot(k):k for k in shots}
    def chk(k,z):
        h,q,o,m=z
        t,p,r,o,m,_=sample_glb(np.arange(len(h))/120,points(z),q,{key:np.column_stack([o,quat(m)])},{},True)
        contacts0=contacts(parts,p,r,o,m)
        count=len(set().union(*contacts0.values()))
        y=w.floor((p[:,1],r,o,m)).min()*1000
        foot=footprint(p,r);cost=max(m['actualMm'] for m in slip(foot,foot).values())
        if count or y<0 or cost>65 or k in ['atk_roll_backward','atk_reap','atk_whirlwind_loop','atk_front']:
            print(stem,k,count,'floor',round(y,1),'slip',int(cost),'wr',round(motion_cost(z)[0]),{k:[min(v),max(v)] for k,v in contacts0.items()})
    for k,z in shots.items():chk(k,z)
    for k,e in links.items():
        if k not in ['link_dash__whirlwind','link_whirlwind__whirlwind','link_sweep__whirlwind_start','link_front__whirlwind','link_dash__reap','link_reap__whirlwind','link_reap__rise']:continue
        z,op=connect(w,e,shots,raw,roles)
        chk(k,z)
if __name__=='__main__':test(sys.argv[1])

