"""Compare mounted accessory geometry at matching frame times and supports."""
from cloth228 import base as original,room as chain,digest
from cloth230 import room
import json,html


def report(candidate=room):
    folders=[original,chain,candidate]
    paths=[f/'accessory228' for f in folders]
    views=[json.loads((p/'measure.json').read_bytes()) for p in paths]
    assert all(v['mount']==views[0]['mount'] and v['served']['studio.js']==digest(f/'studio.js') for v,f in zip(views,folders))
    labels=[f.name[-3:] for f in folders]
    groups=list(views[0]['results'][0]['groups'])
    assert len(groups)==7
    records=[]
    for rows in zip(*(v['results'] for v in views),strict=True):
        assert len({r['t'] for r in rows})==len({r['j'] for r in rows})==1
        assert rows[1]['groups']==rows[2]['groups']
        for key in groups:
            assert all(r['groups'][key]['root']==rows[0]['groups'][key]['root'] for r in rows)
            g=rows[2]['groups'][key]
            assert abs(g['arc']-g['length'])<1e-10
        for meshes in zip(*(r['meshes'] for r in rows),strict=True):
            assert len({(m['name'],m['group'],m['count']) for m in meshes})==1
            records.append(dict(step=rows[0]['j'],name=meshes[0]['name'],group=meshes[0]['group'],metrics=meshes))
    assert len(views[0]['results'])==24
    target=paths[-1]
    page=['''<!doctype html><meta charset=utf-8><title>雨森 · 配件布料比較</title>
<style>body{background:#14202d;color:white;font:16px/1.5 system-ui;max-width:1120px;margin:auto;padding:18px}td,th{padding:7px 10px;text-align:right;border-bottom:1px solid #46586a}div{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}img{width:100%}a{color:#bde5ff}</style>
<h1>雨森 · 跑步配件比較</h1>
<p>同樣的七組掛點、24 步。比較每一步配件擺動前後的渲染網格，數值為毫米。伸長與縮短取所有三角形邊的最大值，位移取所有頂點的最大值。三個版本由左到右排列，最後一欄統計相較第二版，單件單步最大邊長誤差增加超過 0.01 毫米的筆數。</p>
<table><tr><th>組別</th><th>版本</th><th>伸長</th><th>縮短</th><th>位移</th><th>退步筆數</th></tr>''']
    for key in groups:
        entries=[e for e in records if e['group']==key]
        error=lambda m:max(m['maxStretch'],m['maxShrink'])
        reg=sum(error(e['metrics'][2])>error(e['metrics'][1])+.00001 for e in entries)
        for i,label in enumerate(labels):
            values=[max(e['metrics'][i][k] for e in entries)*1000 for k in ['maxStretch','maxShrink','peak']]
            page.append(f'<tr><td>{key}</td><td>{label}</td>'+''.join(f'<td>{v:.3f}</td>' for v in values)+f'<td>{reg if i==2 else ""}</td></tr>')
        print(key,reg,len(entries))
    page.append('</table><p><a href="measure.json">逐步紀錄</a></p>')
    for j in (0,6,12,18,21):
        page.append(f'<h2>跑步第 {j} 步</h2><div>')
        for i in (4,1,3,0,2):
            for folder,label in zip(paths,labels):
                pic=folder/f'{j}_{i}.jpg'
                assert pic.read_bytes()[:2]==b'\xff\xd8'
                page.append(f'<section>{label}<img loading="lazy" src="../../{folder.parent.name}/accessory228/{pic.name}"></section>')
        page.append('</div>')
    (target/'review.html').write_text(''.join(page),encoding='utf8')


if __name__=='__main__':
    report()
