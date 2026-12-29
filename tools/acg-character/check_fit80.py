"""Compare the fixed-cloth study against 79h with the same pose ledger."""
import csv,json,sys
import numpy as np
import check_fit79 as study
from check_collar77 import BASE, ROLES, require

def check(name):
    study.current=BASE/name
    study.other=BASE/'fit79h'
    study.control=BASE/'fit78seat1'
    study.check()
    root=study.current
    html=root/'review.html'
    code=name.removeprefix('fit')
    port=str(json.loads((root/'stage.json').read_bytes())['port'])
    page=html.read_text(encoding='utf8').replace('79h',code).replace('79b','79h').replace('78f','78seat1').replace('18806','18821').replace('18818',port)
    rows=[json.loads(l) for l in (root/'review/rows.jsonl').read_bytes().splitlines()]
    with (root/'edges.csv').open('w',newline='',encoding='utf8') as file:
        out=csv.writer(file)
        out.writerow(['key','phase','band','row','edge_A_mm','edge_B_mm','min_mm'])
        for r in rows:
            for f in r['fit']:
                require(f['drift']==0 and len(f['contact'])==2,'Clothing or strap mismatch '+r['key'])
                for b,band in enumerate(f['contact']):
                    for station in band:
                        out.writerow([r['key'],f['t'],b,*station])
    for role in ROLES:
        frames=[f for r in rows if r['role']==role for f in r['fit']]
        edges=np.array([a[1:] for f in frames for b in f['contact'] for a in b])
        med,p95,peak=np.percentile(edges[:,:2],[50,95,100])
        low=np.percentile(edges[:,2],95)
        info=f'背帶兩邊到衣面的距離中位數 {med:.1f} mm，P95 {p95:.1f} mm，最大 {peak:.1f} mm。各截面最近點的 P95 為 {low:.1f} mm。'
        print(role,med,p95,peak,low)
        head=f'<h2>{role}</h2>'
        page=page.replace(head,head+'<p>'+info+'</p>')
    page=page.replace('<h1>背帶與領襟比較</h1>','<h1>背帶與領襟比較</h1><p>相同姿勢切換背包，受測衣物頂點位移為 0。<a href="edges.csv">兩側間距明細</a>。距離為無符號最近距離，穿插另計。</p>')
    html.write_text(page,encoding='utf8')
    csvfile=root/'contacts.csv'
    csvfile.write_text(csvfile.read_text(encoding='utf8').replace('79b,79h','79h,'+code),encoding='utf8')

if __name__=='__main__':
    check(sys.argv[1])
