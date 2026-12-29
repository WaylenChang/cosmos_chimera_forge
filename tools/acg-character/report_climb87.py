"""Compare matching climb poses and keep original and corrected results distinct."""
import json,sys
from stage_strap76 import BASE
root=BASE/'rain82climb87'
def read(run):
    data=json.loads((root/run/'result.json').read_bytes())
    rows=data['results']
    out={(r['name'],r['t'],r.get('j')):r for r in rows}
    if len(out)!=len(rows):
        raise ValueError('Duplicate samples')
    return out
for idx in range(1,len(sys.argv),2):
    a,b=map(read,sys.argv[idx:idx+2])
    if not a or a.keys()!=b.keys():
        raise ValueError('Sample mismatch')
    for name in ['chr_climb_idle','chr_climb_move']:
        print(name)
        for sample in [a,b]:
            items=[r for k,r in sample.items() if k[0]==name]
            if 'hits' in items[0]:
                totals={}
                for r in items:
                    for key,n in r['hits'].items():
                        if 'Draped silk' not in key:continue
                        group='self' if '|' not in key else 'panels' if key.count('Draped silk')==2 else key.split('|')[1].split('.')[0]
                        totals[group]=totals.get(group,0)+n
                print(totals)
                if sample is b:
                    print('New',[(round(k[1],3),p,n) for k,r in b.items() if k[0]==name for p,n in r['hits'].items() if 'Draped silk' in p and n and not a[k]['hits'].get(p)])
                continue
            rows=[v for r in items for v in r['values']]
            vals=[v['columns'][-1] for v in rows]
            print(len(items),'frames, area range',*[round(f(v['area'] for v in rows),4) for f in [min,max]])
            for metric in ['drop','arc','up']:
                print(metric,*[round(1000*f(c[metric] for c in vals),1) for f in [min,max]])
            print('Worst drop from column 30',round(1000*min(c['drop'] for v in rows for c in v['columns'][2:]),1))
