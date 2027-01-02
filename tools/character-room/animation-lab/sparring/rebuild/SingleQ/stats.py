import json
from pathlib import Path
d=Path('../../../../../.local/rebuild40/SingleQ')
rows=[]
for f in d.glob('*-V-audit.json'):
    rs=json.loads(f.read_bytes())['rows'];rows.extend(rs)
    print(f.stem,len(rs),sum(r['clash'] for r in rs),[(r['slot'],r['clash']) for r in rs if r['clash'] and r['kind']])
    for key in ['gripMM','slipMM','RightLowerArm','RightHand','LeftLowerArm','LeftHand','tipAccel']:
        print(key,max(((r[key],r['slot']) for r in rs if key in r)),end=' ')
    print()
print(len(rows),sum(r['count'] for r in rows),sum(r['kind']=='forward' for r in rows),sum(r['kind']=='reverse' for r in rows))

