"""Compare strap rail coordinates, sampled contact and remount invariants."""
from cloth232 import room,base,digest
import numpy as np
import json,html


def compare(folder=room, reference=base):
    folders=[reference,folder]
    ids=[f.name[-3:] for f in folders]
    a,b=[json.loads((f/'rails232/measure.json').read_bytes()) for f in folders]
    assert a['mount']==b['mount'] and len(a['results'])==len(b['results'])==24
    for f,record in zip(folders,(a,b)):
        assert record['served']['studio.js']==digest(f/'studio.js')
        assert [r['slot'] for r in record['changes']]==['off','original']*2
        assert all(not c['different'] and c['bones']==0 for c in record['changes'])
    shifts=1000*np.array([r['state'] for r in b['results']])
    assert shifts.shape==(24,2,47,3)
    assert np.abs(shifts[:,:,[0,-1]]).max()<1e-7
    assert np.linalg.norm(shifts,axis=-1).max()<=4.00001
    rows=[]
    for l,r in zip(a['results'],b['results'],strict=True):
        assert l['t']==r['t'] and l['rails'].keys()==r['rails'].keys()
        if r['hits'] is None or l['hits'] is None:continue
        for key in sorted(l['hits'].keys()|r['hits'].keys()):
            rows.append([r['j'],key,l['hits'].get(key,0),r['hits'].get(key,0)])
    print(rows)
    checked=[str(r['j']) for l,r in zip(a['results'],b['results']) if None not in (l['hits'],r['hits'])]
    assert checked
    page=['''<!doctype html><meta charset=utf-8><title>雨森 · 肩帶</title>
<style>body{background:#14202d;color:white;font:16px/1.5 system-ui;max-width:920px;margin:auto;padding:18px}td,th{padding:7px 10px;text-align:right;border-bottom:1px solid #46586a}div{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}img{width:100%}</style>
<h1>雨森 · 背包肩帶比較</h1>
<p>跑步 24 步，比較肩帶兩邊和中央的內外層。第 0、6、12、18、21 步檢查服裝與肩帶交叉，僅列有交叉的組合。穿脫背包兩次，上衣、下身網格及骨架均未變動。</p>''']
    page[0]=page[0].replace('第 0、6、12、18、21 步','全部 24 步' if len(checked)==24 else '第 '+'、'.join(checked)+' 步')
    page.append(f'<table><tr><th>步數</th><th>相交三角形配對</th><th>{ids[0]}</th><th>{ids[1]}</th></tr>')
    for row in rows:page.append('<tr>'+''.join(f'<td>{html.escape(str(v))}</td>' for v in row)+'</tr>')
    page.append('</table><p>下表單位為毫米。位移按胸口座標計算。厚度變化取兩個版本對應面間距的差值，並非對裁片的絕對誤差。</p><table><tr><th>部件</th><th>兩版位置差</th><th>兩版厚度差</th><th>原版最大步移</th><th>新版最大步移</th></tr>')
    norm=lambda x:np.linalg.norm(x,axis=-1)
    for key in a['results'][0]['rails']:
        if not key.startswith(('Shoulder strap','Strap pad','Strap leather')):continue
        x,y=[np.array([r['rails'][key] for r in data['results']])*1000 for data in (a,b)]
        thickness=lambda p:norm(p[:,:,::2]-p[:,:,1::2])
        travel=lambda p:norm(np.diff(p,axis=0)).max()
        values=[norm(x-y).max(),np.abs(thickness(x)-thickness(y)).max(),travel(x),travel(y)]
        print(key,np.round(values,4))
        page.append('<tr><td>'+key+'</td>'+''.join(f'<td>{v:.4f}</td>' for v in values)+'</tr>')
    page.append('</table>')
    for j in [12,18,0,6,21,'toggle1','toggle2']:
        label={'toggle1':'卸下背包','toggle2':'重新掛上'}.get(j,f'跑步第 {j} 步')
        page.append(f'<h2>{label}</h2><div>')
        for cam in [0,2,1,3,4]:
            for f in folders:
                pic=f/'rails232'/f'{j}_{cam}.jpg'
                assert pic.read_bytes()[:2]==b'\xff\xd8'
                page.append(f'<section>{f.name[-3:]}<img loading="lazy" src="../../{f.name}/rails232/{pic.name}"></section>')
        page.append('</div>')
    (folder/'rails232/review.html').write_text(''.join(page),encoding='utf8')


if __name__=='__main__':
    compare()
