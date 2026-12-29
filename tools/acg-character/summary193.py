"""Compare matched browser samples. Keep aggregate gains separate from individual regressions."""
from cloth193 import room
from cloth192 import room as trial
from cloth188 import room as control
from review192 import differences,measure,load
import json


def summarize(d):
    clips=[r for key in ('challenge','faces') for r in measure(d,key)]
    total={k:sum(r[k] for r in clips) for k in ['thin','opposed','reversed','armHits','samples']}
    total.update({k:max(r[k] for r in clips) for k in ['gap','warp','width','area']})
    total['time']=[min(r['fit'] for r in clips),max(r['fit'] for r in clips)]
    print(d.name,total)
    return total


def comparison(d,old):
    rows=[r for key in ('challenge','faces') for r in differences(d,old,key)]
    assert len(rows)==648
    out={}
    for k in rows[0]['delta']:
        worst=max(rows,key=lambda r:r['delta'][k])
        out[k]={'increases':sum(k in r['worse'] for r in rows),
                'decreases':sum(r['delta'][k]<-1e-6 for r in rows),
                'worst':[worst['motion'],worst['step'],worst['panel'],worst['delta'][k]]}
        print(k,out[k])
    return out


if __name__=='__main__':
    data={d.name:summarize(d) for d in (control,trial,room)}
    for d in (control,trial):
        data['vs'+d.name[-3:]]=comparison(room,d)
    (room/'summary.json').write_text(json.dumps(data,indent=2))
