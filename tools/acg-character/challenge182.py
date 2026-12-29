"""Replay the three worst grain failures recorded by the 168 all-clip survey."""
from cloth182 import room
from audit164 import audit
import json, os, subprocess, shutil, sys

names=['chr_atk_bow_cone','chr_swim_move','chr_roll_dodge_backward']


def run(folder=room,tag='challenge'):
    runner=(folder/'stress.cjs').read_text()
    original="['chr_atk_sling_whirl','chr_run','chr_interact_pickup']"
    if runner.count(original)!=1:
        raise ValueError('Missing clip selection')
    (folder/'challenge.cjs').write_text(runner.replace(original,json.dumps(names)))
    subprocess.run(['node','challenge.cjs','detail'],cwd=folder,env={**os.environ,'CONTINUOUS':'1','OUT':tag},check=True)
    output=folder/tag
    shutil.copyfile(folder/'studio.js',output/'studio.js')
    audit(output)
    data=json.loads((output/'result.json').read_bytes())
    assert [c['name'] for c in data]==names
    selected={}
    for clip in data:
        rows=clip['rows']
        length=lambda r:max(p[1] for p in r['panels'])
        hits=lambda r:sum(map(len,r['hits']))
        width=lambda r:max(max(abs(p[0]),abs(p[1])) for p in r['strain'])
        selected[clip['name']]=sorted({max(range(len(rows)),key=lambda i:score(rows[i])) for score in [length,hits,width]})
    print(selected,flush=True)
    (output/'selection.json').write_text(json.dumps(selected))
    return selected


def capture(selected,folder=room,tag='challengeShots'):
    js=(folder/'surface.js').read_text()
    a='["chr_run","chr_atk_sling_whirl","chr_interact_pickup"]'
    b='{chr_run:[0,1,2,5,21,22,23],chr_atk_sling_whirl:[2,18],chr_interact_pickup:[19]}'
    assert js.count(a)==js.count(b)==1
    (folder/'challengeShots.js').write_text(js.replace(a,json.dumps(names)).replace(b,json.dumps(selected)))
    (folder/'challengeShots.cjs').write_text((folder/'surface.cjs').read_text().replace("'surface.js'","'challengeShots.js'"))
    subprocess.run(['node','challengeShots.cjs','detail'],cwd=folder,env={**os.environ,'FAST':'1','OUT':tag},check=True)


if __name__=='__main__':
    capture(run())
