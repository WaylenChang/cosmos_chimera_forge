"""Check every measured panel against the two prior browser controls."""
from cloth199 import room as stick
from cloth201 import room as shared
from cloth202 import room
from review192 import differences, series, load
from summary193 import comparison
from pathlib import Path
import json
import re


def verify(key, room=room, shared=shared, signed=False):
    branches=[]
    for clips in zip(*(series(d,key) for d in (stick,shared,room)),strict=True):
        a,b,c=clips
        assert a['name']==b['name']==c['name']
        for i,(x,y,z) in enumerate(zip(a['rows'],b['rows'],c['rows'],strict=True)):
            assert x['t']==y['t']==z['t']
            assert y['bottoms']==z['bottoms']
            if x['bottoms']!=z['bottoms']:
                print('Lower metrics differ from 199',a['name'],i)
                assert x['bottoms'].keys()==z['bottoms'].keys()
            for j in (0,2):
                pair=slice(j,j+2)
                def width(row):
                    return [max(map(abs,r[:2])) for r in row['strain'][pair]]
                assert not any(x['hits'][pair]) and not any(y['hits'][pair])
                keep=all(v<=u for u,v in zip(width(x),width(y)))
                if signed:
                    keep=keep and all(max(0,q[1])<=max(0,p[1]) for p,q in zip(x['strain'][pair],y['strain'][pair]))
                expected=y if keep else x
                for field in ['strain','panels','hits']:
                    assert expected[field][pair]==z[field][pair],(a['name'],i,j,field)
                for actual,prior in zip(z['walls'][pair],expected['walls'][pair]):
                    for field in ['thin','reversed','opposed','areaPct']:
                        assert actual[field]==prior[field],(a['name'],i,j,field)
                if not keep:
                    branches.append([a['name'],i,j])
    return branches


if __name__=='__main__':
    changed=[r for key in ('challenge','faces') for r in verify(key)]
    print("Reverted panel pairs",changed)
    stats=comparison(room,stick)
    data=[r for key in ('challenge','faces') for r in differences(room,stick,key)]
    travel=[{k:r[k] for k in ['motion','step','panel','before','after']} for r in data if r['delta']['peak']>1]
    report={"vs199":stats,"reverted":changed,"peakIncreaseOver1mm":travel}
    (room/'vs199.json').write_text(json.dumps(report,indent=2))
    html=(room/'review.html').read_text(encoding='utf8')
    pictures=re.findall('img src="([^"]+)"',html)
    assert len(pictures)==78 and all((room/f).is_file() for f in pictures)
    print('Images',len(pictures),'Peak increases over one millimetre',len(travel))
