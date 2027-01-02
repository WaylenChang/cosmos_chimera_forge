from preview import *
from skating import yaw
for s in STEMS:
 capture(s);slot='atk_spin' if s=='dual' else 'atk_charged_spin'
 test(s,slot)
 t,h,q,it,c=bake_action(s,slot);p=fk(q,h)
 j=c['event']['tick'];k=c['event']['key'];v=it[k];tip=v[:,:3]+length(k)*matrix(v[:,3:7])[:,:,1]
 a=matrix(v[:,3:7])[:,:,1];x=np.column_stack([h,quat(unpack_q(q)).reshape(len(h),-1),*it.values()])
 r=evaluate(x,list(it),'AC',c)[0]
 blade=a
 a=unpack_q(q)[:,[7,8,9,30,31,32]]
 dif=np.degrees(norm(R.from_matrix((a[1:]@transpose(a[:-1])).reshape(-1,3,3)).as_rotvec())).reshape(-1,6)
 print('leg',np.round(dif.max(0),1),'both mm',round(1000*np.minimum(shoes(p,q,9)[0],shoes(p,q,32)[0]).max(),1))
 for f in [9,32]:
    Y=shoes(p,q,f)[0]
    m=norm(np.diff(p[:,f],axis=0))
    print(f,'floor',round(Y.min()*1000,1),Y.argmin()-j,'jump',m.argmax()-j,round(m.max(),3))
 print('slip',round(r['slide'],1),'phase',np.round(yaw(tip-h)[j-30:j+91:10]).astype(int),'phi',np.round(yaw(blade)[j-30:j+91:10]).astype(int),'speed',round(np.diff(yaw(tip-h))[j-20:j+55].min(),1),'sx',round(norm(np.diff(p[:,9],axis=0)).max(),3))