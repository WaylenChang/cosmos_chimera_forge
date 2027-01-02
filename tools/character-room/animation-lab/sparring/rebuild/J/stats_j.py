"""Comparative metrics computed from reopened banks."""
from pathlib import Path
import json,csv,statistics as stat
D=Path(__file__).resolve().parents[6]/'.local/rebuild40/poles/J'
def audit(t):
    rr=[]
    with (D.parent/'I/actions.csv').open(encoding='utf-8-sig') as f:
        h={(r['stem'],r['name']):float(r['parent_slip']) for r in csv.DictReader(f)}
    for f in t.glob('*.json'):
        if f.stem not in ('spear_2h','banner_2h','scythe','staff_2h','sword_2h','axe_2h','axe_hammer_2h'):continue
        j=json.loads(f.read_bytes())
        print(f.stem,'seam',round(j['seam'][0],7),j['seam'][1:], 'cross',sum(v['after']['crossings'] for v in j['cases'].values()))
        for k,v in j['cases'].items():rr.append((f.stem,k,v['kind'],v['before'],v['after'],h[f.stem,k]))
    for group in ('public','combo','stance'):
        rows=[r for r in rr if r[2]==group]
        if not rows:continue
        print(group,len(rows),'slip H I J fixed',*[round(stat.mean(r[s]['slip'] if s in (3,4) else r[4]['fixedSlip'] if s==6 else r[5] for r in rows),3) for s in (5,3,4,6)],'worse vs I, H, old vs H',sum(r[4]['slip']>r[3]['slip']+1 for r in rows),sum(r[4]['slip']>r[5]+1 for r in rows),sum(r[3]['slip']>r[5]+1 for r in rows))
        print('residual',[(s,k,round(i['slip']),round(j['slip'])) for s,k,g,i,j,h in sorted(rows,key=lambda r:-r[4]['slip'])[:5]])
    print('contacts',[(s,k,j['pairs']) for s,k,g,i,j,h in rr if j['crossings']][:8])
    for key in ('step','elbow','armJerkMm','halfGripMm'):
        print(key,[(s,k,round(i[key],2),round(j[key],2)) for s,k,g,i,j,h in sorted(rr,key=lambda r:-r[4][key])[:3]])
if __name__=='__main__':audit(D)
