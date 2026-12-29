"""Check both sides of the transverse strain distribution against the control."""
from audit202 import verify, stick
from cloth203 import room, base
from signed202 import signed
from summary193 import comparison, summarize
from review192 import differences
import json
import re

if __name__=='__main__':
    keys=('challenge','faces')
    rejected=[r for key in keys for r in verify(key,room,base,True)]
    samples=[r for key in keys for r in signed(key,room,stick)]
    assert len(samples)==648
    (room/'signed.json').write_text(json.dumps(samples,indent=2))
    for field in ('tensionDelta','compressionDelta'):
        print(field,sum(r[field]>1e-6 for r in samples),max(samples,key=lambda r:r[field]))
    assert all(r['tensionDelta']<=1e-6 for r in samples)
    report=dict(rejected=rejected,vs199=comparison(room,stick))
    (room/'vs199.json').write_text(json.dumps(report,indent=2))
    summarize(room)
    print("Reverted pairs",rejected)
    html=(room/'review.html').read_text(encoding='utf8')
    images=re.findall('img src="([^"]+)"',html)
    assert len(images)==78 and all((room/f).is_file() for f in images)
