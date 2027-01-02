from tune import *
from preview import test
from audit_ac import dense
for mode in ('start','finish'):
 slot='atk_flurry_'+mode
 test(s,slot)
 t,h,q,it,c=bake_action(s,slot)
 p=fk(q,h);l=unpack_q(q)
 a=np.degrees(norm(R.from_matrix((l[1:]@transpose(l[:-1])).reshape(-1,3,3)).as_rotvec())).reshape(-1,N)
 print('angular max',[(j,round(a[:,j].max().item(),1),a[:,j].argmax().item()) for j in range(N) if a[:,j].max()>10 and j not in range(15,30) and j<38])
 qd=world(matrix(dense(signfix(quat(l)))));pd=fk(qd,dense(h))
 for k,v in it.items():
    d=side(k);j=14 if d==1 else 37
    g=1000*norm(pd[:,j]+mul(qd[:,j],seat(d,k))-dense(v[:,:3]))
    tip=v[:,:3]+length(k)*matrix(v[:,3:7])[:,:,1]
    print(j,'peak grip, tick, min tipY',g.max().round(2),g.argmax()/2,tip[:,1].min().round(2),tip[:,1].argmin())
 for j in [9,32]:
    y,step=shoes(p,q,j)
    slip=1000*norm(step[:,[0,2]])*(y[1:]<.012)*(y[:-1]<.012)
    print('slide',j,[(i,round(float(slip[i]),1)) for i in np.where(slip>1)[0].tolist()])
 for i in (range(25,72,4) if mode=='start' else range(20,121,6)):
    print(i,np.r_[h[i],q[i,4,:,1],p[i,[8,31],1],*[shoes(p,q,j)[0][i] for j in [9,32]],c['event']['trajectory'][i]].round(2))
