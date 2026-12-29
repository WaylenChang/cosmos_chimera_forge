"""Review the same material load and actual continuous outputs separately."""
from cloth268 import base,room,shoulder,digest
import sys,json


def paired(folder):
    panels={}
    for tag in ['width262','impact246','bowShots','local267']:
        data=json.loads((folder/(tag+'.json')).read_bytes())
        assert data['player']==digest(folder/'studio.js')
        for s in data['samples']:
            assert s['after']==[0]*4
            for f,r in enumerate(s['timings205']):
                key=(262 if tag=='local267' else 258,s['motion'],f)
                if key in panels:
                    assert panels[key]==r
                panels[key]=r
    assert len(panels)==88
    return panels


def validate():
    a,b=map(paired,(base,room))
    assert a.keys()==b.keys()
    for key,r in b.items():
        old=a[key]
        assert r['now']<=old['now']+1e-6 and r['gauge']<.001 and r['residual']<.081
        assert abs(r['after']['areaPct'])<=abs(old['after']['areaPct'])+1e-6
        assert all(r['after'][k]<=old['after'][k] for k in ('thin','reversed','opposed'))
        if key[0]==262:
            assert r['local']['rms']<=old['local']['rms']+1e-9
    changed=sum(b[i]['now']<a[i]['now']-.001 for i in a)
    print('Reduced peak transverse error by more than one micron',changed,'of',len(a))
    for data in (a,b):
        print([sum(r['after'][k] for r in data.values()) for k in ('thin','reversed','opposed')])
    return a,b,changed


def report():
    a,b,count=validate()
    output=room/'views268'
    folders=[shoulder/'bend266',base/'views268',output]
    for f in folders:
        assert json.loads((f/'served.json').read_bytes())['studio.js']==digest(f.parent/'studio.js')
    rows=[json.loads((f/'rows.json').read_bytes()) for f in folders]
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森 · 弓箭右袖</title>
<style>body{max-width:1050px;margin:2em auto;padding:0 1em;background:#121d2c;color:#eff6ff;font:16px/1.6 system-ui}div{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}b{position:sticky;top:0;background:#214062;text-align:center}img{width:100%}table{width:100%}th,td{text-align:right;border-bottom:1px solid #354963;padding:7px}a{color:#a0d8ff}</style>
<h1>雨森 · 拉弓時的右袖</h1>
<p>由動作起點逐步解算。表中列出四片布中最嚴重的橫向布長誤差，單位為 mm。步數由 0 起算。下方依序顯示穿著、右袖、兩個全身角度與左袖。</p>
<table><tr><th>步數</th><th>262</th><th>265</th><th>268</th></tr>''']
    for name in rows[0]:
        peaks=[max(abs(v) for p in data[name] for v in p) for data in rows]
        print(name,peaks)
        page.append(f'<tr><td>{name.split("_")[-1]}</td>'+''.join(f'<td>{v:.2f}</td>' for v in peaks)+'</tr>')
    page.append(f'</table><p>另以 22 組相同輸入比較 265 與 268。共 88 片布，{count} 片的最大橫向誤差降低超過 0.001 mm，沒有布片增加超過 0.000001 mm。固定輸入包含兩份不同歷史的弓箭第 20 步。<a href="../../rain82cloth265/survey265/status.html">265 全動作檢查</a></p>')
    for name in rows[0]:
        page.append(f'<h2>第 {name.split("_")[-1]} 步</h2><div><b>262</b><b>265</b><b>268</b>')
        for i in [0,3,1,2,4]:
            for f in folders:
                path=f/f'{name}_{i}.jpg'
                assert path.is_file()
                page.append(f'<img loading="lazy" alt="{name} 視角 {i}" src="../../{path.relative_to(room.parent).as_posix()}">')
        page.append('</div>')
    (output/'index.html').write_text(''.join(page)+'</html>',encoding='utf8')


if __name__=='__main__':
    if '--check' in sys.argv:validate()
    else:report()
