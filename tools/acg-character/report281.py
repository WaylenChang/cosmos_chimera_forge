from cloth281 import room,base
from report268 import paired


def compare(control=base,candidate=room):
    a,b=map(paired,(control,candidate))
    assert a.keys()==b.keys()
    for i,r in b.items():
        assert r['residual']<.081 and r['gauge']<.001
    for field,fn in [('turn',lambda r:r['edge']['turn']),('total',lambda r:r['edge']['total']),
                     ('width',lambda r:r['now']),('area',lambda r:abs(r['after']['areaPct'])),
                     ('local',lambda r:r['local']['rms']),('rise',lambda r:r['edge']['rise'])]:
        pairs=[(fn(b[i])-fn(a[i]),i) for i in b]
        print(field,sum(d< -1e-6 for d,i in pairs),sum(d>1e-6 for d,i in pairs),min(pairs),max(pairs))
    for s in (a,b):
        print('wall samples',*[sum(r['after'][k] for r in s.values()) for k in ('thin','reversed','opposed')])
    for name in sorted({i[1] for i in a}):
        vals=[i for i in a if i[1]==name]
        print(name,*[round(max(r[i]['now'] for i in vals),2) for r in (a,b)])


if __name__=='__main__':compare()
