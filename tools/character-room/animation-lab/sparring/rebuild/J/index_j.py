"""Build an offline review index from audited CSV receipts. No storage or remote assets."""
from pathlib import Path
import csv,json
D=Path(__file__).resolve().parents[6]/'.local/rebuild40/poles/J'
def rows(name):
    with (D/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def index():
    sources={r['id']:r for r in rows('sources')}
    poses={(r['stem'],r['name']):r for r in rows('arm-screen')}
    forms=rows('actions')
    assert len(forms)==len(poses)==2485
    data=[]
    for r in forms:
        p=poses[r['stem'],r['name']]
        f=sources.get(r['id'],{})
        data.append([r['stem'],r['kind'],r['route'] if r['kind']=='public' else r['name'],r['id'],r['url'],f.get('compare',''),f.get('rig',''),
            *[round(float(p[k]),3) for k in ('I_highRmsMm','highRmsMm')],
            *[round(float(r[k]),2) for k in ('parent_step','step','parent_slip','slip','parent_crossings','crossings','floorMm','soleMm')],
            p['joint'],p['tick'],r['pairs'],f.get('filmRole',''),*[round(float(r[k]),2) for k in ('parent_armJerkMm','armJerkMm','parent_elbow','elbow','fixedSlip')]])
    page=Path(__file__).with_name('review.html').read_text(encoding='utf8')
    (D/'index.html').write_bytes(page.replace('/*ROWS*/[]',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')).encode())
if __name__=='__main__':index()

