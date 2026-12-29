"""Compare the measured run history against 238 including both walls every step."""
import json
from cloth238 import room as control,digest
from cloth240 import room


def running(folder):
    tag=folder/('risk'+folder.name[-3:])
    assert json.loads((tag/'served.json').read_bytes())['studio.js']==digest(folder/'studio.js')
    if (tag/'result.json').exists():
        clips=json.loads((tag/'result.json').read_bytes())
    else:
        clips=json.loads((tag/'clips.jsonl').read_text().splitlines()[0])
    clip=next(c for c in clips if c['name']=='chr_run')
    assert len(clip['rows'])==24
    return clip['rows']


def compare(folder=room):
    rows=[]
    for j,(a,b) in enumerate(zip(running(control),running(folder),strict=True)):
        assert a['t']==b['t'] and a['bottoms']==b['bottoms']
        for i in range(4):
            def read(row):
                wall=row['walls'][i]
                return dict(width=max(map(abs,row['strain'][i][:2])),length=row['panels'][i][1],
                            gauge=row['panels'][i][4],hits=len(row['hits'][i]),
                            peak=wall['travel']['peak'],rms=wall['travel']['rms'],
                            thin=wall['thin'],opposed=wall['opposed'],reversed=wall['reversed'])
            rows.append(dict(step=j,panel=i,old=read(a),new=read(b)))
    for key in rows[0]['old']:
        peaks=[max(row[tag][key] for row in rows) for tag in ['old','new']]
        worse=[(row['step'],row['panel'],round(row['new'][key]-row['old'][key],4)) for row in rows
               if row['new'][key]>row['old'][key]+.001]
        print(key,[round(x,5) for x in peaks],worse[:12])
    (folder/'runningComparison.json').write_text(json.dumps(rows,indent=2,allow_nan=False))


if __name__=='__main__':
    compare()
