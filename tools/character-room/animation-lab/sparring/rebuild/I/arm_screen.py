"""High-frequency arm motion in the character frame. Compare same-duration GLBs."""
from common_i import *
from scipy.signal import butter,sosfiltfilt
import csv
FILTER=butter(3,12,fs=120,output='sos',btype='highpass')
def screen(w,k,cur):
    x,e=read(w,k,cur)
    p=points(x);q=x[1]
    local=mul(transpose(q[:,4])[:,None],p[:,[13,14,36,37]]-p[:,None,4])
    hf=norm(sosfiltfilt(FILTER,local,axis=0,padlen=min(10,len(p)-1)))
    partNames=['rear elbow','rear wrist','guide elbow','guide wrist']
    i,j=np.unravel_index(hf.argmax(),hf.shape)
    angles=[]
    for a,s in HANDS:
        wrist=transpose(q[:,a-1])@q[:,a]
        # Cyclic roll around the forearm and transverse wrist bend are separate.
        d=np.degrees(np.arccos(wrist[:,0,0].clip(-1,1)))
        angles.append(d.max())
    return dict(highRmsMm=float(np.mean(hf**2)**.5*1e3),highPeakMm=float(hf[i,j]*1e3),joint=partNames[j],tick=i,
                wristAxisPeakDeg=max(angles))
def run():
    report=[]
    for stem in BASES:
        w=config(stem);f=path(stem,'I')
        assert load(f)['asset']['extras']['directionI'].get('stage')=='shoe support'
        receipt=sha(f)
        for k,e in w.entries.items():
            a=screen(w,k,False);b=screen(w,k,True)
            r=dict(stem=stem,hash=receipt,name=k,kind='combo' if e.get('combo') else 'stance' if e.get('transition') else 'public')
            r.update({'H_'+key:v for key,v in a.items()})
            r.update(b)
            r['deltaMm']=b['highRmsMm']-a['highRmsMm']
            report.append(r)
        assert receipt==sha(f)
        print(stem,len(w.entries),flush=True)
    with (ROOT_I/'arm-screen.csv').open('w',newline='',encoding='utf-8-sig') as fp:
        output=csv.DictWriter(fp,fieldnames=report[0].keys())
        output.writeheader();output.writerows(report)
    for group in ['public','combo','stance']:
        rows=[r for r in report if r['kind']==group]
        print(group,'RMS',np.mean([r['H_highRmsMm'] for r in rows]),np.mean([r['highRmsMm'] for r in rows]),
            'max',max((r['highPeakMm'],r['name']) for r in rows),'increased >0.1mm',sum(r['deltaMm']>.1 for r in rows))
if __name__=='__main__':run()

