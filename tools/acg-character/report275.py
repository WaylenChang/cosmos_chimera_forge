"""Check paired motion states and expose regressions separately."""
from cloth275 import room as default,base
from report268 import paired

def compare(room=default):
    a,b=map(paired,(base,room))
    assert a.keys()==b.keys()
    for i,r in b.items():
        assert r['now']<=a[i]['now']+1e-6 and r['residual']<.081 and r['gauge']<.001
        assert all(r['after'][k]<=a[i]['after'][k] for k in ('thin','reversed','opposed'))
        assert r['edge']['turn']<=a[i]['edge']['turn']+1e-5
    for field,fn in [('turn',lambda r:r['edge']['turn']),('total',lambda r:r['edge']['total']),
                     ('width',lambda r:r['now']),('area',lambda r:abs(r['after']['areaPct'])),
                     ('local',lambda r:r['local']['rms']),('rise',lambda r:r['edge']['rise'])]:
        pairs=[(fn(b[i])-fn(a[i]),i) for i in b]
        print(field,'improved',sum(d< -1e-6 for d,i in pairs),'worsened',sum(d>1e-6 for d,i in pairs),'best',min(pairs),'worst',max(pairs))
    for s in (a,b):
        print('wall samples',*[sum(r['after'][k] for r in s.values()) for k in ('thin','reversed','opposed')])

if __name__=='__main__':
    compare()
