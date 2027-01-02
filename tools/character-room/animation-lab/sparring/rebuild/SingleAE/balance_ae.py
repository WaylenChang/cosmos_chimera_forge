"""Per-half-key mechanics on the served launch, roll, landing and five pivots."""
from audit_ae import *
from inertia import sampled
from balance import barycenter
from report import csvout
def run():
    out=[];facts=[]
    for s in STEMS:
        capture(s)
        for b in ('AD','AE'):
            rows,_,keys,_=tracks(s,b)
            for slot,(raw,c) in rows.items():
                air=slot.startswith('atk_flurry_')
                if 'spin' not in slot and not air:continue
                x=raw.astype(float)
                q=world(matrix(dense(signfix(x[:,3:215].reshape(-1,N,4)))))
                h=dense(x[:,:3]);p=fk(q,h)
                it={k:np.c_[dense(x[:,i:i+3]),unitq(dense(signfix(x[:,i+3:i+7]))),dense(x[:,i+7:i+10])] for k,i in zip(keys,range(215,x.shape[1],10))}
                m=barycenter(p,it);v=np.gradient(m,axis=0)*240
                tilt=np.degrees(np.arccos(q[:,4,0,1].clip(-1,1)))
                azimuth=np.degrees(np.unwrap(np.arctan2(q[:,4,2,1],q[:,4,1,1])))
                def turn(i):
                    if air:return np.degrees(np.unwrap(np.arctan2(q[:,i,2,2],q[:,i,1,2])))
                    return np.degrees(np.unwrap(np.arctan2(q[:,i,0,2],q[:,i,2,2])))
                waist=turn(1);chest=turn(4)
                wind=(waist-chest+180)%360-180
                soles=[shoes(p,q,j)[0]*1000 for j in (9,32)]
                lower=np.minimum(*soles)
                def flex(i):
                    return np.degrees(np.arccos(dot(unit(p[:,i]-p[:,i-1]),unit(p[:,i+1]-p[:,i])).clip(-1,1)))
                bends=np.stack([flex(i) for i in (8,31,13,36)],1)
                tag=dict(stem=s,bank=b,slot=slot)
                I,L=sampled(p,it) if air else (None,None)
                for i in range(len(x)*2-1):
                    r=dict(**tag,key=i/2,sec=i/240,comX=m[i,0],comY=m[i,1],comZ=m[i,2],
                        vx=v[i,0],vy=v[i,1],vz=v[i,2],leftMM=soles[0][i],rightMM=soles[1][i],
                        hipDeg=waist[i],chestDeg=chest[i],waistDeg=wind[i],
                        kneeL=bends[i,0],kneeR=bends[i,1],elbowL=bends[i,2],elbowR=bends[i,3])
                    if air:
                        r.update(axisErrorDeg=tilt[i],precession=azimuth[i]-azimuth[0],axisY=q[i,4,1,1],axisZ=q[i,4,2,1])
                        if i<len(I):r.update(momentX=I[i],momentumX=2*L[i])
                    out.append(r)
                summary=dict(**tag,waistRange=np.ptp(wind),minFloorMM=lower.min(),peakLowerMM=lower.max(),
                    minAxisError=tilt.min(),maxAxisError=tilt.max(),kneeRange=np.ptp(bends[:,:2],axis=0).min(),
                    elbowRange=np.ptp(bends[:,2:],axis=0).min(),signedTravel=m[-1,2]-m[0,2])
                if slot.endswith('loop'):summary.update(precession=azimuth[-1]-azimuth[0],direction=np.max(np.diff(azimuth)))
                if slot.endswith('start'):
                    u=m[80:137]
                    summary.update(backwardMM=-np.minimum(0,np.diff(u[:,2])).sum()*1000,
                        minRise=v[80:137,1].min(),peakReverseL=2*L[80:136].min(),
                        armImpulse=norm(np.diff(p[106:148:2,[13,14,36,37]],axis=0,n=3)).max()*1000)
                if slot.endswith('finish'):
                    summary.update(dropSpeed=v[100,1],absorption=m[100,1]-m[120,1],
                        lowestKey=np.argmin(m[:,1])/2,brake=v[120,1])
                if not air:
                    i=c['event']['tick']*2
                    summary.update(hipAdvance=waist[i+128]-waist[i-82],
                        supportPeakMM=soles[0][i-40:i+96].max())
                facts.append(summary)
    csvout('mechanics.csv',out);csvout('findings.csv',facts)
    print(len(out),'motion samples')
    for r in facts:
        if r['bank']=='AD' and 'spin' in r['slot']:continue
        print(r['bank'],r['stem'],r['slot'],{k:round(float(v),3) for k,v in r.items() if k not in ['stem','bank','slot']})
if __name__=='__main__':run()
