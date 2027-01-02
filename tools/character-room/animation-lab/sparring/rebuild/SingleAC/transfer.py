"""Frame evidence specific to AC. Positive Y is up. Coordinates in metres."""
from audit_ac import *
from report import csvout
from balance import barycenter
from actions import PHASES
def record():
    out=[];spin=[];legs=[];axes=[]
    for s in STEMS:
        capture(s)
        for b in ['AB','AC']:
            for name0 in ['atk_spin' if s=='dual' else 'atk_charged_spin']+(['atk_flurry_start','atk_flurry_loop','atk_flurry_finish'] if s=='dual' else [])+(list(PHASES) if s in STEMS[-2:] else []):
                t,p,q,it,c=get('B',name(s,b),name0)
                tag=dict(stem=s,bank=b,action=name0)
                com=barycenter(p,it)
                soles=[shoes(p,q,j)[0] for j in (9,32)]
                axis=q[:,4,:,1];horiz=unit(p[:,4]-p[:,1])
                # Heading around the body's long axis, independent of bank.
                def facing(j):
                    tilt=np.arctan2(q[:,j,0,1],q[:,j,1,1])
                    v=spin_matrix(0,0,np.degrees(tilt))@q[:,j]
                    return np.degrees(np.unwrap(np.arctan2(v[:,0,2],v[:,2,2])))
                hip=facing(1);chest=facing(4)
                delta=(hip-chest+180)%360-180
                foot=np.minimum(*soles)
                if 'flurry' in name0:
                    for f in range(len(p)):
                        out.append(dict(**tag,tick=f,time=t[f],soleMM=1000*foot[f],axisDeg=np.degrees(np.arcsin(axis[f,0].clip(-1,1))),
                          spineDeg=np.degrees(np.arcsin(horiz[f,0].clip(-1,1))),hipDeg=hip[f],chestDeg=chest[f],separationDeg=delta[f],
                          centerY=com[f,1],centerSpeedY=np.gradient(com[:,1])[f]*120,rotationDPS=np.gradient(chest)[f]*120))
                    if name0.endswith('start'):
                        lift=np.where(foot[:66]<.012)[0][-1]
                        print(b,'release',lift,out[lift-len(p)])
                if 'spin' in name0 or 'flurry' in name0:
                    a=c['event']['tick']
                    spin.append(dict(**tag,hipPeakDPS=np.gradient(hip).max()*120,chestPeakDPS=np.gradient(chest).max()*120,
                        maxHipLead=delta.max(),minHipLead=delta.min(),hitHipLead=delta[a],leadRange=np.ptp(delta)))
                if name0 in PHASES:
                    v,shield=it.values();frame=matrix(shield[:,3:7]);point=shield[:,:3]+.18*frame[:,:,2]
                    tool=matrix(v[:,3:7]);travel=norm(np.diff(point,axis=0))
                    edge=mul(transpose(frame),v[:,:3]-shield[:,:3])
                    a=c['event']['tick']
                    for i in range(len(t)):
                        axes.append(dict(**tag,tick=i,xMM=edge[i,0]*1000,yMM=edge[i,1]*1000,zMM=edge[i,2]*1000,
                            forward=tool[i,2,2 if s=='axe_1h' else 1],leftMM=soles[0][i]*1000,rightMM=soles[1][i]*1000,
                            centerY=com[i,1],centerForwardMPS=np.gradient(com[:,2])[i]*120))
                    d=json.loads((AC/(s+'.json')).read_bytes())[b][name0]
                    legs.append(dict(**tag,tick=a,nearFloorMM=d['slide'],maxStepMM=d['peakSlide'],arc=travel.sum(),peak=travel.max()*120,
                        impact=travel[a-1]*120,centerForwardMPS=np.diff(com[:,2])[a-1]*120,gripZmm=edge[a,2]*1000,
                        workingCos=axes[a-len(t)]['forward']))
    for f,r in [('axis',out),('waist',spin),('charge',legs),('support',axes)]:csvout(f+'.csv',r)
    for x,y in zip(legs[:3]+legs[6:9],legs[3:6]+legs[9:12]):
        print(y['stem'],y['action'],[round(y[k]/x[k],4) for k in ['nearFloorMM','arc','peak','impact']],round(y['gripZmm'],1))
        assert min(y[k]/x[k] for k in ['arc','peak','impact'])>.9999
    return out
spin_matrix=spin
if __name__=='__main__':record()
