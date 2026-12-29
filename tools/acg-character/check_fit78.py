"""Matched shoulder clearance and folded return diagnostics in millimeters."""
from check_collar77 import check, BASE
import json
import sys
import numpy as np

def samples(root):
    run = 'quick' if root == 'fit78base' else 'review'
    path = BASE / root / run / 'rows.jsonl'
    for line in path.read_text(encoding='utf8').splitlines():
        row = json.loads(line)
        for f in row['fit']:
            if f['mode']=='dressed':
                yield (row['key'],f['time']), f['measure']

if __name__=='__main__':
    root=sys.argv[1]
    check(root,'review')
    before=dict(samples('fit78base'))
    after=dict(samples(root))
    for group in ('edge','top','under','hood'):
        keys=[k for k in before if group in before[k]]
        a,b=[np.array([m[k][group] for k in keys]) for m in (before,after)]
        all_samples=np.array([m[group] for m in after.values() if group in m])
        if not np.isfinite(all_samples).all():
            raise ValueError(group)
        if group=='edge':
            for x in [a,b,all_samples]:
                print('Yeh min/mean/p95/max',np.round([x.min(),x.mean(),np.percentile(x,95),x.max()],2))
            print('Wider matched stations',int((b>a).sum()),'of',a.size)
        elif group=='hood':
            print('Hood rear extent before/after in local coordinates',-a.min(),-b.min())
        else:
            print('Amemori',group,'minimum span, maximum span, minimum area',
                  np.round([all_samples[:,0].min(),all_samples[:,1].max(),all_samples[:,2].min()],3))
