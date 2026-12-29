"""Compare garment motion in world space, retaining all regressions by panel."""
from cloth185 import room,base
from paired166 import paired
from review167 import load
import json,math


def compare(before,after):
    paired(before,after)
    clips=[]
    for a,b in zip(load(before,'result.json'),load(after,'result.json'),strict=True):
        rows=[]
        for i,(x,y) in enumerate(zip(a['rows'],b['rows'],strict=True)):
            for j,(p,q) in enumerate(zip(x['walls'],y['walls'],strict=True)):
                prev=p['travel']
                now=q['travel']
                assert all(math.isfinite(x) for x in [prev['peak'],prev['rms'],now['peak'],now['rms']])
                if not i:assert prev['peak']==now['peak']==0
                rows.append(dict(step=i,panel=j,old=prev,new=now,
                                 peakIncrease=now['peak']-prev['peak'],rmsIncrease=now['rms']-prev['rms']))
        def peak(key,field):
            row=max(rows,key=lambda r:r[key][field])
            return [round(row[key][field],3),row['step'],row['panel']]
        summary=dict(name=a['name'],oldPeak=peak('old','peak'),newPeak=peak('new','peak'),
                     oldRms=peak('old','rms'),newRms=peak('new','rms'),
                     worsened=sum(r['peakIncrease']>1 for r in rows))
        print(summary)
        clips.append(dict(**summary,rows=rows))
    (after/'travel.json').write_text(json.dumps(clips,indent=2))
    return clips


if __name__=='__main__':
    compare(base/'travel',room/'challenge')
