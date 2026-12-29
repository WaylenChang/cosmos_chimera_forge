"""Summarize matched end-to-end distances, contact identities and strain."""
import math,sys,statistics,json,hashlib
from pathlib import Path
from urllib.request import urlopen
from report321 import root,room,ref,PIN,compare
from resume_cut319 import MODEL,GLB
from survey321 import candidate

def audit(names):
    archive=root/('focus321_'+names[0])/'player.js'
    player=archive if archive.exists() else room/'studio.js'
    pin=hashlib.sha256(player.read_bytes()).hexdigest()
    if not archive.exists():
        if player.read_bytes()!=candidate().encode():raise ValueError('Build drift')
        for asset,digest in [('studio.js',pin),(MODEL,GLB)]:
            with urlopen('http://127.0.0.1:19122/'+asset,timeout=15) as r:
                if hashlib.sha256(r.read()).hexdigest()!=digest:raise ValueError(asset)
    ref.PINS.update({320:(19121,PIN),321:(19122,pin)})
    base=ref.load(320,'pair')|ref.load(320,'checks')
    trials={}
    for suffix in names:
        clips=ref.load(321,suffix)
        if trials.keys()&clips.keys():raise ValueError('Duplicate capture')
        trials.update(clips)
    if set(trials) not in [{'chr_pet_s'},set(base)]:raise ValueError('Incomplete focus set')
    for name,clip in trials.items():
        before=base[name]
        print(name)
        for x,y,lost,new in compare(before,clip):
            moves=[]
            for k in x['pieces']:
                p,q=x['extra'][k],y['extra'][k]
                if p['anchor']!=q['anchor']:raise ValueError((name,k,'pin'))
                if not k.startswith('Knife'):continue
                def chord(u):return 1000*statistics.mean(math.dist(a,b) for a,b in zip(u['hem'],u['anchor'],strict=True))
                drop=1000*statistics.mean(a[1]-b[1] for a,b in zip(p['hem'],q['hem'],strict=True))
                moves.append((p['part'],k,chord(p),chord(q)-chord(p),drop,abs(p['slide']),abs(q['slide'])))
            print(x['step'],'lost/new',lost,new,'orientation',ref.metrics(x)[:2],ref.metrics(y)[:2])
            for part in ['Red skirt','Over skirt']:
                items=[t for t in moves if t[0]==part]
                # Track a fixed subset chosen solely from the control.
                shortest=sorted(items,key=lambda t:t[2])[:5]
                print(part,'shortest 5 mean gain/drop',*[round(statistics.mean(t[j] for t in shortest),3) for j in [3,4]],'moved',sum(abs(t[3])>.001 for t in items),'peak edge',*[round(max(t[j] for t in items),3) for j in [5,6]])
if __name__=='__main__':audit(sys.argv[1:])
