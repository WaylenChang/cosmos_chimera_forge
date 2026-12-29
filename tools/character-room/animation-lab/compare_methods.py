"""Publish synchronized noncommercial model comparisons and a reproducible report."""
import itertools
import json
import math
import statistics
from pose_marks import MARKS
from temporal_trial import temporal
from publish_trial import CACHE, CATALOG, valid, grip_check

LABELS={'A':'原版','B':'RTMW','C':'ViTPose++-L','D':'DWPose-L','E':'多模型共識','F':'共識＋光流'}
# The short Wilds source is a near-duplicate of the first 215 frames of m59_6.
EXCLUDE={'m59_11'}


def point(body,j):
    if j<len(body) and body[j][2]>=.45:
        return (body[j][0]*400,body[j][1]*225)


def landmarks(frames,marks):
    hits=total=0
    for i,groups in marks.items():
        body=frames[i][1]
        for refs,indices in zip(groups,[(0,),(5,6),(11,12)]):
            if not refs:
                continue
            found=[point(body,j) for j in indices]
            total+=len(refs)
            hits+=max(sum(p is not None and math.dist(p,q)<=12 for p,q in zip(order,refs))
                      for order in itertools.permutations(found))
    return [hits,total]


def jump_scores(frames):
    # An isolated displacement followed by a return is an inspection cue.
    jumps={}
    eligible=0
    for i in range(1,len(frames)-1):
        a,b,c=frames[i-1:i+2]
        if c[0]-a[0]>175:
            continue
        for j in range(13):
            x,y,z=(point(f[1],j) for f in (a,b,c))
            if not x or not y or not z:
                continue
            eligible+=1
            if math.dist(x,z)<=18 and math.dist(x,y)>25 and math.dist(y,z)>25:
                jumps.setdefault(str(i),[]).append(j)
    return jumps,eligible


def consensus(layers):
    """Choose observed joints supported by at least two methods, without filling time gaps."""
    frames=[]
    details={}
    for i,(ms,_) in enumerate(layers['A']['frames']):
        bodies={k:layer['frames'][i][1] for k,layer in layers.items()}
        spans=[math.dist(point(b,1),point(b,7)) for b in bodies.values() if point(b,1) and point(b,7)]
        radius=max(5,min(14,.26*statistics.median(spans))) if spans else 8
        result=[]
        fingers=[]
        for j in range(15):
            obs={k:point(b,j) for k,b in bodies.items() if point(b,j)}
            votes=[]
            for k,p in obs.items():
                delta=[math.dist(p,q) for q in obs.values() if math.dist(p,q)<=radius]
                if len(delta)>=2:
                    votes.append((-len(delta),sum(delta),k))
            if not votes:
                result.append([0,0,0])
                continue
            winner=min(votes)[2]
            result.append([*bodies[winner][j][:2],1])
            if j in (5,6):
                available=[]
                for k,p in obs.items():
                    if math.dist(p,obs[winner])>radius:
                        continue
                    for side,coords in layers[k].get('details',{}).get(str(i),{}).get('fingers',[]):
                        if side==j:
                            available.append(coords)
                for hand in available:
                    if any(other is not hand and max(math.hypot((a-x)*400,(b-y)*225)
                              for (a,b),(x,y) in zip(hand,other))<radius*.55 for other in available):
                        fingers.append([j,hand])
                        break
        frames.append([ms,result])
        if fingers:
            details[str(i)]={'fingers':fingers}
    return dict(model=LABELS['E'],frames=frames,details=details,valid=sum(valid(p) for _,p in frames))


def score(layer,annotations,marks,window):
    frames=layer['frames']
    selected=[p for ms,p in frames if window[0]*1000<=ms<window[1]*1000]
    if not selected:
        raise ValueError(window)
    jumps,eligible=jump_scores(frames)
    return dict(whole=[layer['valid'],len(frames)],phase=[sum(map(valid,selected)),len(selected)],
                marks=landmarks(frames,marks),grip=grip_check(frames,annotations),
                jumps=[sum(map(len,jumps.values())),eligible],inspect=list(map(int,jumps)),
                flow=sum(map(len,layer.get('repairs',{}).values())),hands=sum('fingers' in p for p in layer.get('details',{}).values()))


def compare(key,entry):
    data=json.loads((CACHE/f'{key}.json').read_bytes())
    layers={'A':data,'B':data['trial']}
    times=[t for t,_ in data['frames']]
    for code in ['C','D']:
        layer=json.loads((CACHE/f'{key}.{code}.json').read_bytes())
        if layer.pop('sha256')!=data['sha256'] or layer['model']!=LABELS[code]:
            raise ValueError((key,code))
        layers[code]=layer
    layers['E']=consensus(layers)
    layers['F']=temporal(CACHE/f'{key}.mp4',layers['E'],[layers[c] for c in 'ABCD'],valid)
    layers['F']['model']=LABELS['F']
    marks=MARKS.get(key,{})
    stats={}
    window=entry[6].get('window',[0,data['duration']])
    for code,layer in layers.items():
        if [t for t,_ in layer['frames']]!=times or layer['valid']!=sum(valid(p) for _,p in layer['frames']):
            raise ValueError((key,code,'frames'))
        stats[code]=score(layer,data.get('details',{}),marks,window)
    if data.get('comparison',{}).get('layers') != {c:layers[c] for c in 'CDEF'}:
        data.pop('pose3d',None)
    data['comparison']=dict(layers={c:layers[c] for c in 'CDEF'},labels=LABELS,
                            stats=stats,marks=marks,window=window)
    return data,stats


def main():
    catalog=json.loads(CATALOG.read_bytes())
    reports={}
    pending=[]
    for key,entry in catalog.items():
        if len(entry)<7 or not entry[6].get('trial'):
            continue
        data,stats=compare(key,entry)
        reports[key]=stats
        path=CACHE/f'{key}.json'
        tmp=path.with_suffix('.compare.tmp')
        tmp.write_text(json.dumps(data,allow_nan=False,separators=(',',':')),encoding='utf8')
        pending.append((tmp,path))
        print(key,' '.join(f"{k} {v['phase'][0]}/{v['phase'][1]}" for k,v in stats.items()))
    if len(pending)!=9:
        raise ValueError('Wrong number of test clips')
    total={}
    for code in LABELS:
        selected=[v[code] for k,v in reports.items() if k not in EXCLUDE]
        total[code]={metric:[sum(v[metric][i] for v in selected) for i in range(2)]
                     for metric in ['whole','marks','grip','jumps']}
        print(code,total[code])
    for tmp,path in pending:
        tmp.replace(path)
    report=dict(labels=LABELS,summary=total,excluded=sorted(EXCLUDE),clips=reports)
    (CACHE/'comparison-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')


if __name__=='__main__':
    main()
