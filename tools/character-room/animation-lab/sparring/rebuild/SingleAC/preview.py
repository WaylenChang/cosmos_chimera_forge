"""Compare hit placement and radius before packing any transition graph."""
from action_ac import *
from audit_ac import evaluate
def test(s,slot):
    t,h,q,it,c=bake_action(s,slot)
    x=np.column_stack([h,quat(unpack_q(q)).reshape(len(h),-1),*it.values()])
    row,values=evaluate(x,list(it),'AC',c)
    print('peak',round(row['jerk'],2),round(row['grip'],2),round(row['wrist'],2),round(row['floorMM'],2),end=' ')
    if row['cross'] or row.get('lost') or row['grip']>2:
        print('flag',s,slot,row['cross'],row.get('firstCross'),row.get('lost'),row['grip'])
    if slot in PHASES:print(slot,'floor,slide,peak,elbow',np.round([row['floorMM'],row['slide'],row['peakSlide'],row['elbow']],3),h[-1])
    if slot in PHASES:
        j=c['event']['tick'];print('velocity',np.round([np.diff(h[:,2])[j-1]*120,norm(np.diff(np.asarray(c['event']['trajectory']),axis=0))[j-1]*120,bend(q,14).max(),bend(q,37).max()],2))
    if not ('flurry' in slot or 'spin' in slot):return
    e=c['event'];k=e['key'];a=e['tick']
    def stats(v):
        tip=v[:,:3]+length(k)*matrix(v[:,3:7])[:,:,1];speed=norm(np.diff(tip,axis=0))*120
        return tip[a],np.array([np.sum(speed),norm(np.ptp(tip,axis=0)),speed.max(),speed[a-1]])
    old,baseline=stats(get('B',name(s,'AB'),slot)[3][k]);hit,now=stats(it[k])
    print(s,slot,'at',hit.round(2),'diff',(hit-old).round(2),'ratios',(now/baseline).round(5))
if __name__=='__main__':
 for s in STEMS:
    capture(s)
    if s in SHIELDS:
        for slot in PHASES:test(s,slot)
    for a in load(pathq(s,'AB'))['animations']:
        slot=a['name']
        if 'flurry' in slot or 'spin' in slot:test(s,slot)

