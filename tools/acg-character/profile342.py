"""Profile both real fine-grid worker threads separately from live playback."""
from collections import Counter
import json
import subprocess
import time
import test335
from perf342 import room,release


def profile(folder):
    test335.room=folder
    script=test335.program()
    out=folder/('worker'+str(time.time_ns()))
    out.mkdir()
    print(out,flush=True)
    subprocess.run(['node','--cpu-prof','--cpu-prof-dir='+str(out),'-',
        release.BASE/'rain82cloth293/bowShots/result.json',folder/'strip329.wasm','13'],
        input=script.encode(),check=True,creationflags=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0))
    return out


def analyze(out):
    totals=Counter()
    inclusive=Counter()
    workers=0
    for file in out.glob('*.cpuprofile'):
        cpu=json.loads(file.read_bytes())
        nodes={n['id']:n for n in cpu['nodes']}
        parents={i:n['id'] for n in nodes.values() for i in n.get('children',[])}
        names={i:n['callFrame']['functionName'] for i,n in nodes.items()}
        if 'prefix336' not in names.values() or 'prepare' not in names.values():
            continue
        workers+=1
        for i in cpu['samples']:
            if names[i] in ('(idle)','(program)'):
                continue
            totals[names[i]]+=1
            seen=set()
            while i:
                seen.add(names[i])
                i=parents.get(i)
            inclusive.update(seen)
    release.require(workers==2,'Missing worker profile')
    for title,counts in [('Self',totals),('Inclusive',inclusive)]:
        print(title,[(name,round(n*100/totals.total(),2)) for name,n in counts.most_common(25)])


if __name__=='__main__':
    analyze(profile(room))
