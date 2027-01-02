"""Rank visible artifacts and candidate regressions by actor, action and branch."""
import json
from pathlib import Path
import numpy as np
import sys
D=Path(__file__).resolve().parents[6]/'.local/rebuild40/poles/I'
for f in sorted(D.glob('*.json')):
    d=json.loads(f.read_bytes())
    if not isinstance(d,dict) or 'cases' not in d or 'stem' not in d:continue
    print(f.stem)
    for category in ['public','combo','stance']:
        rows={k:r for k,r in d['cases'].items() if r['kind']==category}
        if not rows:continue
        def vals(k,v='after'):return np.array([r[v][k] for r in rows.values()])
        def hi(k):return max((r['after'][k],n) for n,r in rows.items())
        print(category,'delta',[(k,round(float(vals(k,'before').mean()),2),round(float(vals(k).mean()),2),round(float(vals(k).max()),2)) for k in ['armJerkMm','hipAccelMm','step','tipStep','slip']],'hits',sum(vals('crossings')),'low',round(min(vals('floorMm')),2),'grip',round(max(vals('nativeGripMm')),3),round(max(vals('halfGripMm')),3))
        if '-v' in sys.argv:print([(k,hi(k)[1],rows[hi(k)[1]]['after']['armAt']) for k in ['armJerkMm','step','tipStep','nativeGripMm']])
        if '-s' in sys.argv and category=='public' and f.stem=='spear_2h':
            for n,r in rows.items():
                if 'angle' in r['after']:print(n,[(round(r[v]['angle']), round(r[v]['velocityAt'][2],2), round(r[v]['drawMm']), round(r[v]['reachHip'],2), round(r[v]['armJerkMm'],1)) for v in ('before','after')])

