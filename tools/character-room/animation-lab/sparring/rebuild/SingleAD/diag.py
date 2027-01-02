from tune import *
from audit_ad import evaluate,dense
from continuous import angle
def sample(slot):
    t,h,q,it,c=bake_action(s,slot)
    row,_=evaluate(np.column_stack([h,quat(unpack_q(q)).reshape(len(h),-1),*it.values()]),list(it),'AD',c)
    p=fk(q,h);mass=barycenter(p,it)
    z=world(matrix(dense(signfix(quat(unpack_q(q))))));pd=fk(z,dense(h))
    print(slot,np.round(performance(slot),4),'grip,slip,floor,lost,cross',np.round([row['grip'],row['slide'],row['floorMM'],row.get('lost',0),row['cross']],2))
    for k,v in it.items():
        d=side(k);j=14 if d==1 else 37
        g=1000*norm(pd[:,j]+mul(z[:,j],seat(d,k))-dense(v[:,:3]))
        def metrics(v):
            a=matrix(v[:,3:7])[:,:,1]
            tip=v[:,:3]+length(k)*a
            vel=norm(np.diff(tip,axis=0))*120
            return [vel.argmax(),round(vel.max(),2),round(vel.sum()/120,2)]
        a=matrix(v[:,3:7])[:,:,1]
        u=slice(68,None) if slot.endswith('start') else slice(0,15) if slot.endswith('finish') else slice(None)
        print(j,'g',g.argmax()/2,round(g.max(),3),'deg/s',round(120*np.diff(angle(a[u],True)).min(),2),'top',*metrics(v),'AC',*metrics(get('B',name(s,'AC'),slot)[3][k]))
    if slot.endswith('start'):
        w=norm(R.from_matrix(q[1:,4]@transpose(q[:-1,4])).as_rotvec())*180/np.pi
        print('head',w[45:76].round(1),'vel',np.round(120*np.diff(mass[38:73],axis=0)[::3,1:],2))
    if slot.endswith('loop'):
        print('axis',np.degrees(np.arccos(q[:,4,0,1].clip(-1,1)))[::4].round(1))
        for i in (8,31,13,36):
            a=np.degrees(np.arccos(np.clip(dot(unit(p[:,i]-p[:,i-1]),unit(p[:,i+1]-p[:,i])),-1,1)))
            print(i,np.round(a[::6],1))
if __name__=='__main__':
 for n in ('start','loop','finish'):sample('atk_flurry_'+n)
