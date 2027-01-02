"""Local entry and exit tests before writing any new edges."""
from build_ac import *
from support import adjust
from deltas import sample
from audit_ac import evaluate
def take(s,slot):
    t,h,q,it,c=bake_action(s,slot)
    local={}
    for k,v in it.items():
        sign=side(k);j=14 if sign==1 else 37
        rel=transpose(q[:,j])@matrix(v[:,3:7])
        if dagger(k):rel=spin(0,-sign*180*np.array(c['turns'][k]),0)@rel
        local[k]=quat(rel),v[0,7:]
    return h,quat(unpack_q(q)),local,c,fk(q,h),quat(q)
def cases():
 for s,a,b in [('sword_shield_guard','atk_shield_charge_loop','atk_charged_spin'),('sword_shield_guard','atk_charged_spin','atk_front'),('dual','atk_flurry_finish','atk_melee_sweep_r'),('dual','atk_flurry_finish','atk_melee_front_l')]:
    capture(s)
    v=json.loads((AC/(s+'.json')).read_bytes())['edges']['sq_'+a+'__'+b]
    d,r,span=v['depart'],v['resume'],v['frames']-1
    A,B=take(s,a),take(s,b)
    print(a,b,d,r,span)
    for f in ([0,-3,-6,-9,-12] if 'spin' in b else [0,3,6]):
        x,c=bridge(A,B,d+(0 if 'spin' in b else f),r+(f if 'spin' in b else 0),'queue',span)
        y=adjust(x,c['density'])
        z=y[::c['density']]
        q=world(matrix(z[:,3:215].reshape(-1,N,4)));p=fk(q,z[:,:3])
        J=norm(np.diff(p[:,[13,14,36,37]],n=3,axis=0)).max()*1000
        print(f,round(sample(y,c),2),round(J,2))
if __name__=='__main__':cases()
