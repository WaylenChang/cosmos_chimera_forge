"""Verify local pairs and refresh review statistics in the lab catalog."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[2]/'.local/pose-lab'
catalog = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'sources.json'
sources = json.loads(catalog.read_bytes())
seen = set()
samples = usable = 0
for key,entry in sources.items():
    movie = CACHE/(key+'.mp4')
    pose = json.loads((CACHE/(key+'.json')).read_bytes())
    sha = hashlib.sha256(movie.read_bytes()).hexdigest()
    if sha != pose['sha256'] or sha in seen:
        raise ValueError(key)
    seen.add(sha)
    info = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_type,duration','-of','json',str(movie)]))['streams']
    if len(info)!=1 or info[0]['codec_type']!='video':
        raise ValueError(key)
    duration = float(info[0]['duration'])
    frames = pose['frames']
    times = [f[0] for f in frames]
    if any(t>=s for t,s in zip(times,times[1:])) or abs(duration-times[-1]/1000)>.25:
        raise ValueError((key,times[:3],times[-1],duration))
    usable += pose['valid']
    samples += len(frames)
    valid = [sum(p[2]>=.45 for p in points)>=8 for _,points in frames]
    if sum(valid)!=pose['valid']:
        raise ValueError('Invalid score: '+key)
    windows = pose.get('motionWindows',[])
    if not windows or any(not (0 <= a <= peak <= b <= duration+.01 and b-a>=.1 and score>=0)
                          for a,b,peak,score in windows):
        raise ValueError('Invalid motion windows: '+key)
    counts = {}
    for i,parts in pose.get('details',{}).items():
        assert 0<=int(i)<len(frames)
        for name in ('fingers','shield','blades'):
            if name in parts:
                counts[name] = counts.get(name,0)+1
        for hand,points in parts.get('fingers',[]):
            assert hand in [5,6] and len(points)==21
            assert all(0<=x<=1 and 0<=y<=1 for x,y in points)
        for axis in parts.get('blades',[])+([parts['shield']] if 'shield' in parts else []):
            assert len(axis)==2 and all(0<=x<=1 and 0<=y<=1 for x,y in axis)
    if counts:
        if len(entry)==6:
            entry.append({})
        entry[6]['details']=counts
    elif len(entry)>6:
        entry[6].pop('details',None)
    if len(entry)>6 and 'window' in entry[6]:
        start,end = entry[6]['window']
        hits = [ok for t,ok in zip(times,valid) if start*1000<=t<end*1000]
        if not 0<=start<end<=duration or not hits:
            raise ValueError('Invalid review window: '+key)
        entry[6]['hits'] = [sum(hits),len(hits)]
        print(key,sum(hits),len(hits))
    entry[3:6]=[round(100*pose['valid']/len(frames)),round(duration,2),len(pose['jumps'])]
    if not pose['valid']:
        print('no readable samples:',key)
print(len(seen),samples,usable)
catalog.write_text(json.dumps(sources,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
