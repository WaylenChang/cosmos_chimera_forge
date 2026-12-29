"""Check exact playback cadence and parity with independent mounted samples."""
from wrap309 import WrapProgress,roster,names,inputs,room
from report309 import check
from PIL import Image
import json,math

def confirm():
    job=room/'wrap309'
    for k,v in inputs().items():
        assert json.loads((job/k).read_bytes())==v
    data=roster()
    assert len(data)==159 and sum(len(t) for _,_,t in data)==5935
    assert sum(t[-1]-t[-2]<1e-6 for _,_,t in data)==53
    p=WrapProgress()
    p.update(job)
    assert p.clips>0
    with (job/'clips.jsonl').open('rb') as f:
        for i in range(p.clips):
            c,=json.loads(next(f))
            name=c['name']
            rows=c['rows']
            with Image.open(job/f'{i}.jpg') as im:
                assert im.size==(1440,864)
                im.verify()
            if (room/'lower289'/name/'walls.json.gz').exists():
                for s in check(name):
                    j=s['step']
                    for k in (0,1,2,3,6):
                        peak=max(v[k] for v in rows[j]['pieces'].values())
                        assert abs(peak-s['after'][4 if k==6 else k])<1e-6,(name,j,k,peak)
            edge=p.bounds[i][1]
            print(p.bounds[i],p.entries[i][-1])
            print('Wrap phases',[round(r['phase'],7) for r in rows[-5:]])
            print('Max longitudinal and gauge errors mm',*[max(p[k] for r in rows[-5:] for p in r['panels']) for k in [1,4]])
if __name__=='__main__':confirm()
