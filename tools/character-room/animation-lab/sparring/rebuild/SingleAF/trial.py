from action_af import *
from audit_af import evaluate,dense
from skating import yaw
from level import ENTRY,EXIT
def trial(s):
    capture(s);slot='atk_spin' if s=='dual' else 'atk_charged_spin'
    t,h,q,it,c=bake_action(s,slot);p=fk(q,h)
    z=np.column_stack([h,quat(unpack_q(q)).reshape(len(h),-1),*it.values()])
    r,_=evaluate(z,list(it),'AF',c)
    i=c['event']['tick'];a,b=c['level']
    print(s,'grip,jerk,cross,elbow,wrist',np.round([r['grip'],r['jerk'],r['cross'],r['elbow'],r['wrist']],2))
    for k,v in it.items():
        if 'shield' in k:continue
        j=14 if side(k)==1 else 37
        d=matrix(v[:,3:7])[:,:,1];tip=v[:,:3]+length(k)*d
        def stats(v):
            z=v[:,:3]+length(k)*matrix(v[:,3:7])[:,:,1];vel=norm(np.diff(z,axis=0))*120
            return np.r_[vel.sum()/120,norm(np.ptp(z,axis=0)),vel.max(),vel[i-1],z[i,2]]
        old=get('B',name(s,'AD'),slot)[3][k]
        seg=slice(a,b+1)
        def delta(y):
            w=yaw(y)
            return (w[-1]-w[0],np.diff(w).min()*120)
        print('min',[(int(np.diff(yaw(y[seg])).argmin())-20) for y in (tip-h,v[:,:3]-h,d)],'speeds, bend',np.round([*delta(tip[seg]-(tip[seg].max(0)+tip[seg].min(0))/2),*[delta(y[seg])[1] for y in (tip-h,v[:,:3]-h,d)],bend(q,j)[seg].max()],1))
        print(j,'angle tip lever axis',np.round([yaw(w)[b]-yaw(w)[a] for w in (tip-h,v[:,:3]-h,d)],1),
            'height',tip[a:b+1,1].min().round(3),tip[a:b+1,1].max().round(3),
            'ratios',np.round(stats(v)/stats(old),3),'bend',round(bend(q,j).max(),1))
if __name__=='__main__':
    for stem in STEMS:trial(stem)
