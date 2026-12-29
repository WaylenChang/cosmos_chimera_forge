"""Cross-check complete motion records against the isolated comparison and reference poses."""
from survey309 import inputs,room,base,PieceProgress
from paired309 import compare,baseline,job
from report309 import check
from PIL import Image
import json

def confirm():
    survey=room/'survey309'
    for name,expected in inputs().items():
        assert json.loads((survey/name).read_bytes())==expected
    pairs=json.loads((job/'compared.json').read_bytes())
    refs=baseline()
    actions=PieceProgress()
    with (survey/'clips.jsonl').open('rb') as f:
        for i,line in enumerate(f):
            if not line.endswith(b'\n'):break
            c,=json.loads(line)
            actions.record(c)
            with Image.open(survey/f'{i}.jpg') as im:
                assert im.size==(1440,864)
                im.verify()
            if i<len(refs):
                assert compare(refs[i],c)==pairs[i],c['name']
            if (room/'lower289'/c['name']/'walls.json.gz').exists():
                for sample in check(c['name']):
                    r=c['rows'][sample['step']]
                    before=sample['after']
                    for k in [0,1,2,3,6]:
                        measured=max(p[k] for p in r['pieces'].values())
                        assert abs(measured-before[4 if k==6 else k])<1e-6
                    assert sum(len(x) for _,x in r['thighs'])==before[8]
    assert actions.entries
    print(len(actions.entries),'complete actions',sum(x[1] for x in actions.entries),'poses')
    print('Last flags',actions.entries[-1][-1])

if __name__=='__main__':confirm()
