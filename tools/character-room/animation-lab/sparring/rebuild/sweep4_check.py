"""R4 replay gates for coordination, contact and 828C lineage."""
from sweep4 import *
from sweep3_check import measure

def stats(stem):
    t,p,q,items,meta=get('B',stem,'attack')
    mat=matrix(next(iter(items.values()))[:,3:7])
    def peak(direction):
        v=np.abs(np.gradient(turn(direction),t))
        return float(t[np.argmax(np.where((t>.78)&(t<1.31),v,-1))])
    sequence={k:peak(v) for k,v in [('hips',q[:,1,:,2]),('chest',q[:,4,:,2]),
       ('rightShoulder',q[:,34,:,2]),('rightArm',p[:,37]-p[:,35]),('blade',mat[:,:,1])]}
    def slip(j,start,end):
        return float(norm(np.ptp(p[(t>=start)&(t<=end),j],axis=0))*1000)
    joints={}
    for j,s in [(14,1),(37,-1)]:
        a=p[:,j-1]-p[:,j-2];b=p[:,j]-p[:,j-1]
        angle=section(a,b)
        forearm=q[:,j-2].swapaxes(-1,-2)@q[:,j-1]
        step=forearm[1:]@forearm[:-1].swapaxes(-1,-2)
        wrist=section(b,q[:,j,:,0]*s)
        joints[BONES[j]]=dict(peakWristBend=float(max(wrist)),elbowAtStrike=float(angle[meta['event']['tick']]),
            peakForearmLocalSpeed=float(np.max(np.degrees(R.from_matrix(step).magnitude())/np.diff(t))))
    return dict(peakYawTime=sequence,peakTwist=float(np.max(abs(turn(q[:,4,:,2])-turn(q[:,1,:,2])))),
       pivotAnkleRangeMm=slip(32,.44,.89),strikeAnkleRangeMm=slip(9,1.15,1.52),joints=joints)
if __name__=='__main__':
    proof=measure(SLOT4,DEST4,4)
    assert sha(DEST)==R3==load(DEST4)['asset']['extras']['motionParent']
    a,b=stats(SLOT3),stats(SLOT4)
    assert b['peakTwist']<a['peakTwist']
    u=b['peakYawTime']
    assert u['hips']<u['chest']<=u['rightShoulder']<u['blade']
    assert b['pivotAnkleRangeMm']<1 and b['strikeAnkleRangeMm']<1
    assert all(j['peakWristBend']<a['joints'][k]['peakWristBend'] for k,j in b['joints'].items())
    proof.update(comparison=dict(R3=a,R4=b))
    print(json.dumps(proof['comparison']))
    (WORK/'r4-validation.json').write_text(json.dumps(proof,indent=2),encoding='utf8')

