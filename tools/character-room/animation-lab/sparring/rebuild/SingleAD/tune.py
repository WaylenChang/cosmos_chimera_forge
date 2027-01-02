from action_ad import *
import wheel_ad
from inertia import sampled
s='dual';capture(s)
def performance(slot):
    t,h,q,it,c=bake_action(s,slot)
    k=c['event']['key'];a=c['event']['tick']
    def m(v):
        tip=v[:,:3]+length(k)*matrix(v[:,3:7])[:,:,1];speed=norm(np.diff(tip,axis=0))*120
        return np.array([np.sum(speed),norm(np.ptp(tip,axis=0)),speed.max(),speed[a-1]])
    z=m(it[k])/m(get('B',name(s,'AC'),slot)[3][k])
    if slot.endswith('loop'):
        i,l=sampled(fk(q,h),it)
        sp=np.diff(np.unwrap(np.arctan2(q[:,4,2,2],q[:,4,1,2])))
        return np.r_[z,l.min(),l.std()/l.mean(),np.corrcoef(sp,i)[0,1],np.degrees(sp.min())*120]
    return z
