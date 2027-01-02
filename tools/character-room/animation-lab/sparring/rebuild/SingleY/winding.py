"""Axial rate is the relative rotation increment projected along the parent shaft.
Integrated excursions can include carriage through a roll. They are review flags."""
from audit_y import *
import csv
def winding():
    out=[]
    joints=[13,14,36,37]
    for s in STEMS:
        for b in 'XY':
            rows,edges,keys,meta=tracks(s,b)
            for id,(x,c) in {**rows,**edges}.items():
                q=matrix(dense(signfix(x[:,3:215].reshape(-1,N,4)[:,joints])))
                inc=np.rad2deg(R.from_matrix((q[1:]@transpose(q[:-1])).reshape(-1,3,3)).as_rotvec().reshape(len(q)-1,4,3))
                axial=inc[:,:,0]
                bend=np.rad2deg(np.arccos(np.clip(q[:,:,0,0],-1,1)))
                excursion=np.ptp(np.vstack([np.zeros(4),axial.cumsum(0)]),axis=0)
                for i,j in enumerate(joints):
                    out.append(dict(stem=s,stage=b,edge=id in edges,slot=id,bone=BONES[j],peakSwing=round(bend[:,i].max(),3),peakSwingAt=bend[:,i].argmax()/(2*c.get('density',1)),axialTravel=round(excursion[i],3),axialStep120=round(abs(axial[:,i]).max()*2*c.get('density',1),3)))
    with (Y/'winding.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=out[0]);wr.writeheader();wr.writerows(out)
    for v,edge in [('X',False),('Y',False),('Y',True)]:
        a=[r for r in out if r['stage']==v and r['edge']==edge]
        print(v,edge,len(a),[(k,max((r[k],r['stem'],r['slot'],r['bone']) for r in a)) for k in ['peakSwing','axialTravel','axialStep120']])
if __name__=='__main__':winding()
