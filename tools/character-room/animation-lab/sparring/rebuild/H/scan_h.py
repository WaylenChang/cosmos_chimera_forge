from audit_h import *
from poles_f_arm import reroute
from poles_e import joint_continuity
def scanStaff():
 w=config('staff_2h');shots={};raw={}
 for r,k in w.roles.items():
    z,e=read(w,k,True);shots[r]=z;raw[r]=(*z,grips(z,w)[:,:,1],opening(e))
 roles={k:r for r,k in w.roles.items()}
 for role in ['atk_dash','atk_sweep']:
    k=w.links[w.roles[role]][w.roles[START]]
    for tick in (20,25,29,32,39,41,45,47,51):
        e=copy.deepcopy(w.entries[k]);e['resume']=tick;e['frames']=max(68,e['frames'])
        z,op=connect(w,e,shots,raw,roles);wrists(z);z=transfer(w,w.parts,k,z,op)
        e['guideOpen']=op.tolist();m,_=measure(w,z,e)
        print(role,tick,*[round(m[key],2) for key in ['crossings','elbow','step','floorMm','halfGripMm']],flush=True)
def scanAxes():
 for stem in ('axe_2h','axe_hammer_2h'):
    w=config(stem)
    for r in ['adv_roll','atk_roll_backward','atk_front','atk_roll_right','atk_roll','link_whirlwind_finish__sweep_r']:
        if w.roles.get(r,r) not in w.entries:continue
        z,e=read(w,w.roles.get(r,r),True);b,_=measure(w,z,e)
        v=copy7(z);reroute(v);joint_continuity(v,quint((np.minimum(np.arange(size(v)),np.arange(size(v))[::-1])-1)/6))
        a,_=measure(w,v,e)
        print(stem,r,[(k,round(b[k],1),round(a[k],1)) for k in ['elbow','bodyStep','step','crossings']])
if __name__=='__main__':scanStaff();scanAxes()

