"""Attach the local, noncommercial test layers without replacing earlier estimates."""
from pathlib import Path
import json
import math
import hashlib
import statistics

HERE=Path(__file__).resolve().parent
CACHE=HERE.parents[2]/'.local/pose-lab'
CATALOG=HERE/'sources.json'


def valid(points):
    return sum(p[2]>=.45 for p in points)>=8


def grip_check(frames,annotations):
    # Proximity to the nearest visible wrist only. No left/right or grip correctness claim.
    count=near=0
    for i,parts in annotations.items():
        for grip,_ in parts.get('blades',[]):
            count+=1
            wrists=frames[int(i)][1][5:7]
            near+=any(s>=.45 and math.hypot((x-grip[0])*400,(y-grip[1])*225)<12 for x,y,s in wrists)
    return [near,count]


def publish(key,entry):
    path=CACHE/(key+'.json')
    base=json.loads(path.read_bytes())
    new=json.loads((CACHE/(key+'.checked.json')).read_bytes())
    assert base['sha256']==new['sha256']==hashlib.sha256((CACHE/(key+'.mp4')).read_bytes()).hexdigest()
    assert [ms for ms,_ in base['frames']]==[ms for ms,_ in new['frames']]
    assert new['valid']==sum(valid(body) for _,body in new['frames'])
    window=(entry[6].get('window') if len(entry)>6 else None) or [0,base['duration']]
    before=after=gains=losses=hands=0
    for i,(ms,body) in enumerate(new['frames']):
        assert len(body)==15 and all(math.isfinite(n) for p in body for n in p)
        prev=base['frames'][i][1]
        if window[0]<=ms/1000<window[1]:
            before+=valid(prev)
            after+=valid(body)
            gains+=int(valid(body) and not valid(prev))
            losses+=int(valid(prev) and not valid(body))
        row=new['details'].get(str(i))
        if row:
            row['fingers']=[[w,h] for w,h in row['fingers'] if body[w][2]>=.45]
            if not row['fingers']:
                del new['details'][str(i)]
            else:
                assert all(len(h)==21 for _,h in row['fingers'])
                hands+=1
    ct=CACHE/(key+'.ct.json')
    if ct.exists():
        obj=json.loads(ct.read_bytes())
        assert obj['sha256']==base['sha256']
        assert all(0<=int(i)<len(base['frames']) for i in obj['details'])
        new['equipment']=obj['details']
        err=[max(row[3:]) for row in obj['residuals']]
        print(key,'CoTracker3',len(obj['details']),'samples, checked endpoints',len(err),
              'over 9px',sum(e>9 for e in err),'median',statistics.median(err) if err else None)
    new.pop('sha256')
    if base.get('trial',{}).get('frames') != new['frames']:
        base.pop('pose3d',None)
        base.pop('comparison',None)
    base['trial']=new
    temp=path.with_suffix('.publish.tmp')
    temp.write_text(json.dumps(base,allow_nan=False,separators=(',',':')),encoding='utf8')
    temp.replace(path)
    if len(entry)==6:
        entry.append({})
    entry[6]['trial']=new['model']
    return dict(total=len(base['frames']),baseline=base['valid'],trial=new['valid'],
                originalGrip=grip_check(base['frames'],base.get('details',{})),
                trialGrip=grip_check(new['frames'],base.get('details',{})),
                fingers=hands,window=window,before=before,after=after,gained=gains,lost=losses)


if __name__=='__main__':
    catalog=json.loads(CATALOG.read_bytes())
    result={}
    for key in ['nio42','nio2','nio5','nio11','e28','nio38','nio17','m59_6','m59_11']:
        result[key]=publish(key,catalog[key])
        print(key,result[key])
    (CACHE/'trial-report.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    tmp=CATALOG.with_suffix('.next.json')
    tmp.write_text(json.dumps(catalog,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    tmp.replace(CATALOG)
