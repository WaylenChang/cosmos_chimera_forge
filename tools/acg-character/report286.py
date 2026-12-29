"""Compare signed panel errors and corresponding mounted views."""
from cloth283 import room as control
from cloth284 import room as raw
from cloth286 import room,digest
from report268 import paired
import json

def report(room=room):
    folders=[p/'load284' for p in (control,raw,room)]
    for f in folders:
        served=json.loads((f/'served.json').read_bytes())
        assert served['studio.js']==digest(f.parent/'studio.js')
        assert served['amemori_sumiha-astra_fit.glb']==digest(room.parent/'rain82drape155/amemori_sumiha.glb')
    data=[json.loads((f/'rows.json').read_bytes()) for f in folders]
    assert len(data[0])==5 and all(d.keys()==data[0].keys() for d in data)
    version=room.name[-3:]
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森 · 拉弓與跑步</title>
<style>body{max-width:1100px;margin:2em auto;background:#102031;color:#edf5fc;font:16px/1.6 system-ui}a{color:#a8e4ff}table{width:100%;font-variant-numeric:tabular-nums}th,td{text-align:right;border-bottom:1px solid #456;padding:6px}th,b{position:sticky;top:0;background:#213951}div{display:grid;grid-template-columns:repeat(3,1fr);gap:.4em;text-align:center}img{width:100%}</style>
<h1>雨森 · 拉弓與跑步</h1>
<p>從動作起點連續解算。每格列出右袖兩片布各自偏離裁片最多的一排，單位為 mm。正值表示拉伸，負值表示壓短。各版使用相同的 155 模型與穿戴設定。</p>
<table><tr><th>動作與步數</th><th>283</th><th>284</th><th>286</th></tr>''']
    page[0]=page[0].replace('>286<',f'>{version}<')
    for name in data[0]:
        assert all(len(d[name])==4 and all(len(p)==2 and p[0]<=p[1] for p in d[name]) for d in data)
        cells=[' ／ '.join(f'{max(p,key=abs):+.2f}' for p in d[name][:2]) for d in data]
        print(name,cells)
        page.append(f'<tr><td>{name}</td>'+''.join(f'<td>{v}</td>' for v in cells)+'</tr>')
    page.append('</table>')
    a,b=map(paired,(control,room))
    assert a.keys()==b.keys()
    page.append('<h2>固定輸入檢查</h2><p>另外重算 22 組相同輸入，每組四片袖布。此表統計逐片變化，包含兩組歷史不同的拉弓第 20 步。</p><table><tr><th>量測</th><th>減少</th><th>增加</th><th>持平</th><th>增加最多的位置</th></tr>')
    for name,fn in [('橫向誤差 mm',lambda r:r['now']),('包邊折角 °',lambda r:r['edge']['turn']),('布面面積誤差百分點',lambda r:abs(r['after']['areaPct'])),('上翹量 mm',lambda r:r['edge']['rise'])]:
        diffs=[(fn(b[i])-fn(a[i]),i) for i in b]
        down=sum(x< -1e-6 for x,i in diffs)
        up=sum(x>1e-6 for x,i in diffs)
        worst,(src,motion,f)=max(diffs)
        label=['右一','右二','左一','左二'][f]
        page.append(f'<tr><td>{name}</td><td>{down}</td><td>{up}</td><td>{88-down-up}</td><td>{motion} {label} +{worst:.3f}</td></tr>')
    page.append('</table>')
    for name in data[0]:
        page.append(f'<h2>{name}</h2><div><b>283</b><b>284</b><b>{version}</b>')
        for k in [0,3,1,2,4]:
            for f in folders:
                img=f/f'{name}_{k}.jpg'
                assert img.is_file()
                page.append(f'<img loading="lazy" alt="{name} {k}" src="../{img.relative_to(room.parent).as_posix()}">')
        page.append('</div>')
    (room/f'load{version}.html').write_text(''.join(page)+'</html>',encoding='utf8')

if __name__=='__main__':report()
