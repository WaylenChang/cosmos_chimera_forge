from action_ac import *
from audit_ac import evaluate
s='dual';capture(s)
for slot in ['atk_flurry_start','atk_flurry_finish','atk_flurry_loop']:
 t,h,q,it,c=bake_action(s,slot);p=fk(q,h)
 units=unpack_q(q)
 speed=np.degrees(np.arccos(np.clip((np.trace(units[1:]@transpose(units[:-1]),axis1=2,axis2=3)-1)/2,-1,1)))
 corners=[v[:,:3]+length(k)*matrix(v[:,3:7])[:,:,1] for k,v in it.items()]
 com=barycenter(p,it)
 feet=[shoes(p,q,j)[0] for j in (9,32)]
 print(slot,'tip/hand min Y',np.min(np.array(corners)[:,:,1]),p[:,[14,37],1].min(),'com peak change',norm(np.diff(com,n=2,axis=0)).max()*14400)
 print([(BONES[j],round(float(speed[:,j].max()),1),int(speed[:,j].argmax())) for j in [1,2,3,4,7,8,9,30,31,32,12,35]])
 if slot.endswith('loop'):continue
 idx=np.arange(26,91,4) if slot.endswith('start') else np.arange(4,56,4)
 print('tick hip tilt, sternum tilt, body tilt, com height and speed Y, shoe clearance')
 print(np.c_[np.arange(len(t)),*[np.degrees(np.arcsin(a.clip(-1,1))) for a in [q[:,1,0,1],q[:,4,0,1],unit(p[:,4]-p[:,1])[:,0]]],com[:,1],np.gradient(com[:,1])*120,*feet][idx].round(2))

