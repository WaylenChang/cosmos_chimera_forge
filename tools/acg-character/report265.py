"""Compare garment geometry on unique incoming states and expose any panel regressions."""
from cloth265 import room,ROOT,digest
from pathlib import Path
import json


def read(v):
    folder=ROOT/f'rain82cloth{v}'
    frames={}
    for tag in ['width262','impact246','bowShots']:
        data=json.loads((folder/(tag+'.json')).read_bytes())
        assert data['player']==digest(folder/'studio.js')
        for s in data['samples']:
            assert len(s['timings205'])==4 and s['after']==[0]*4
            for f,r in enumerate(s['timings205']):
                key=s['motion'],f
                assert key not in frames or frames[key]==r
                frames[key]=r
    assert len(frames)==76
    return frames


def report():
    versions={v:read(v) for v in range(262,266)}
    ref=versions[262]
    keys=['thin','reversed','opposed']
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="UTF-8"><title>雨森 · 布面厚度</title>
<style>body{margin:3em auto;max-width:1050px;padding:0 1em;font:16px/1.6 system-ui;background:#111b27;color:#edf4fa}th,td{padding:7px;border-bottom:1px solid #3c5570;text-align:right}table{width:100%}a{color:#9cdcff}td:first-child{text-align:left}</style>
<h1>雨森 · 內外層間距與翻面</h1>
<p>使用 258 版固定輸入，逐片比較 19 個不重複姿勢，共 76 片袖布。每片測 4,480 個三角形。沿外層法線的間距小於對應頂點距離一半時列為偏薄，低於零也計入反向。內外層法線相反另列。三類可能重疊。</p>
<p><a href="survey265/status.html">265 版全動作檢查</a> · <a href="hold265/review.html">穿著與單袖近拍</a></p>
<table><tr><th>版本</th><th>偏薄</th><th>反向</th><th>法線相反</th><th>橫向誤差增加的布片</th></tr>''']
    for v,data in versions.items():
        assert data.keys()==ref.keys()
        sums=[sum(r['after'][key] for r in data.values()) for key in keys]
        larger=sum(r['now']>ref[i]['now']+1e-6 for i,r in data.items())
        if v==265:
            assert not larger
            for i,r in data.items():
                assert r['gauge']<.001 and r['residual']<.081
                assert all(r['after'][k]<=ref[i]['after'][k] for k in keys)
        page.append('<tr>'+''.join(f'<td>{n}</td>' for n in [v,*sums,larger])+'</tr>')
    page.append('</table><p>264 版有 31 片橫向誤差增加。265 版沿用 262 版接縫反應，保留 263 版內襯調整，另外限制彎曲時的布長。下表比較 262 與 265 的四片總數。固定輸入無法代替連續測試。</p><table><tr><th>姿勢</th><th>偏薄</th><th>反向</th><th>法線相反</th></tr>')
    for name in sorted({i[0] for i in ref}):
        page.append(f'<tr><td>{name}</td>')
        for key in keys:
            pair=[sum(versions[v][name,f]['after'][key] for f in range(4)) for v in [262,265]]
            page.append(f'<td>{pair[0]} → {pair[1]}</td>')
        page.append('</tr>')
    (room/'wall265.html').write_text(''.join(page)+'</table></html>',encoding='utf8')


if __name__=='__main__':
    report()
