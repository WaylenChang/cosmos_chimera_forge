"""Inspect the exported attack, in the moving handle frame and the global frame."""
from sweep5 import *
from sweep_audit import data
from sweep3_check import measure
from sweep4_check import stats

def grip_stats(stem):
    t,p,q,o,m,X,I,Y,owners,meta=data('B',stem=stem)
    local=m.swapaxes(-1,-2)@q[:,14]
    angles=np.unwrap(np.arctan2(local[:,2,0],local[:,0,0]))
    tick=meta['event']['tick']
    # Distances to the grip axis at finger vertices, not a penetration volume.
    fingers={}
    for base in [14,37]:
        for j in range(base+1,base+16,3):
            finger=X[:,(owners>=j)&(owners<j+3)]
            radii=norm(finger[:,:,[0,2]]).min(1)*1000
            fingers[BONES[j]]=list(map(float,[radii.min(),radii.max()]))
    return dict(rollRangeDeg=float(np.rad2deg(np.ptp(angles))),
       palmXAtStrike=float(-q[tick,14,0,1]),thumbSideMin=float(local[:,1,2].min()),
       indexLeadMinMm=float(1000*dot(p[:,18]-p[:,27],m[:,:,1]).min()),
       nearestFingerVerticesMm=fingers,**stats(stem))

if __name__=='__main__':
    assert sha(DEST4)==R4==load(DEST5)['asset']['extras']['motionParent']
    a,b=grip_stats(SLOT4),grip_stats(SLOT5)
    print(json.dumps([a,b]),flush=True)
    proof=measure(SLOT5,DEST5,5,offset=grip_offset)
    assert b['rollRangeDeg']<.01 and b['palmXAtStrike']<-.5
    assert b['thumbSideMin']>.8 and b['indexLeadMinMm']>30
    assert all(11<=lo<=hi<14 for lo,hi in b['nearestFingerVerticesMm'].values())
    u=b['peakYawTime']
    assert u['hips']<u['chest']<=u['rightShoulder']<u['blade']
    assert b['pivotAnkleRangeMm']<1 and b['strikeAnkleRangeMm']<1
    proof.update(comparison=dict(R4=a,R5=b))
    (WORK/'r5-validation.json').write_text(json.dumps(proof,indent=2),encoding='utf8')
