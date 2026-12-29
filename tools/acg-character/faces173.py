"""Compare all rendered face tests at identical clip steps and audit the sampler."""
from cloth173 import room,base
from review167 import load
from strain170 import compare
import json
import subprocess
from cloth173 import here


def verified(d):
    rows={}
    for clip in load(d/'faces','result.json'):
        for i,row in enumerate(clip['rows']):
            for j,wall in enumerate(row['walls']):
                if wall['count']!=4480:
                    raise ValueError('Shell topology drift')
                rows[(clip['name']+'_'+str(i),j)]=wall
    if len(rows)!=78*4:
        raise ValueError('Step count')
    script = (here/'check173.cjs').read_text().replace('// INSERT',(here/'measure173.js').read_text())
    probe = json.loads(subprocess.check_output(['node','-',d/'surface/result.json'],input=script.encode()))
    checked = {(x['motion'],x['panel']):x for x in probe}
    if len(checked)!=40:
        raise ValueError('Reference count')
    drift = []
    for ref in load(d/'surface','normal.json'):
        k=(ref['motion'],ref['panel'])
        sample=checked[k]
        if abs(rows[k]['areaPct']-sample['areaPct'])>1e-5 or any(rows[k][field]!=sample[field] for field in ['thin','opposed','reversed']):
            drift.append(dict(key=k,continuous=rows[k],capture=sample))
        if (sample['reversed'],sample['thin'],sample['opposed']) != (
                ref['reversedFaces'],ref['thinFaces'],ref['opposedNormals']
        ) or abs(sample['areaPct']-ref['areaPct'])>1e-5:
            raise ValueError((k,sample,ref))
    print(d.name,'separate capture differences',[r['key'] for r in drift])
    (d/'faces/capture_drift.json').write_text(json.dumps(drift,indent=2))
    return rows


def audit(room=room,base=base):
    compare(base/'faces',room/'faces')
    a,b=verified(base),verified(room)
    assert a.keys()==b.keys()
    diff={}
    for key in ['reversed','thin','opposed']:
        worse=[(k,b[k][key]-a[k][key]) for k in a if b[k][key]>a[k][key]]
        worse.sort(key=lambda v:-v[1])
        before=sum(v[key] for v in a.values())
        after=sum(v[key] for v in b.values())
        print(key,before,after,len(worse),worse[:3])
        diff[key]=dict(before=before,after=after,worse=worse)
    print('Peak area deviation',max((abs(v['areaPct']),k) for k,v in b.items()))
    (room/'faces/comparison.json').write_text(json.dumps(diff,indent=2))
    return diff


if __name__=='__main__':
    audit()
