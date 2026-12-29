"""Check where transverse load accumulates on mounted sleeve panels."""
from paired309 import baseline,room
from pathlib import Path
from tempfile import TemporaryDirectory
import os,json,base64,subprocess
import numpy as np

def sample(c):
    name=c['name']
    rows=c['rows']
    peak=max(range(len(rows)),key=lambda i:max(p[1] for p in rows[i]['strain']))
    steps=sorted({0,max(0,peak-2),peak,min(len(rows)-1,peak+2),len(rows)-1})
    source=room.parent/'rain82cloth262'
    runner=(source/'surface.cjs').read_text().replace('19062/',str(json.loads((room/'stage.json').read_bytes())['port'])+'/').replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
    js=(source/'surface.js').read_text()
    ref=(room/'mineHold.js').read_text()
    js=js.replace('  function shot(',ref[ref.index(' function probe('):ref.index(' const bind=panels.map')]+ '  function shot(')
    js=js.replace('["chr_run","chr_atk_sling_whirl","chr_interact_pickup"]',json.dumps([name])).replace('{chr_run:[0,1,2,5,21,22,23],chr_atk_sling_whirl:[2,18],chr_interact_pickup:[19]}',json.dumps({name:steps}))
    js=js.replace("shot('sleeves'),shot('world',1.57),shot('world',3.14)","shot('world'),shot('world',1.57),shot('world',3.14),shot('world',-.78),shot('Right'),shot('Left')").replace(')*2.05',')*3.45')
    dest=room/'loads307'/name
    with TemporaryDirectory(dir=room) as tmp:
        d=Path(tmp)
        (d/'surface.js').write_text(js)
        (d/'capture.cjs').write_text(runner)
        subprocess.run(['node',d/'capture.cjs','detail'],env={**os.environ,'OUT':'sample','FAST':'1'},check=True,timeout=480)
        for f in ('mount.json','served.json'):
            assert json.loads((d/'sample'/f).read_bytes())==json.loads((room/'survey307'/f).read_bytes())
        data=json.loads((d/'sample/result.json').read_bytes())
        assert data['summary']==[f'{name}_{j}' for j in steps]
        dest.mkdir(parents=True,exist_ok=True)
        records=[]
        for j,s in zip(steps,data['results'],strict=True):
            for k,(p,cut,expected) in enumerate(zip(s['panels'],s['source'],rows[j]['strain'],strict=True)):
                def edge(a):
                    return np.linalg.norm(np.diff(np.array(a).reshape(-1,3)[:2337].reshape(41,57,3),axis=1),axis=-1)*1000
                rest=edge(cut)
                delta=edge(p['points'])-rest
                lines=delta.sum(axis=1)
                np.testing.assert_allclose([lines.min(),lines.max()],expected[:2],atol=.001)
                i=int(lines.argmax())
                records.append(dict(step=j,panel=k,side=p['side'],row=i,change=lines.tolist(),length=float(rest[i].sum()),edges=delta[i].tolist()))
            for k,url in enumerate(s['pictures']):
                (dest/f'{j}_{k}.jpg').write_bytes(base64.b64decode(url.split(',')[1],validate=True))
        (dest/'loads.json').write_text(json.dumps(records,allow_nan=False))
        a=max(records,key=lambda x:max(x['change']))
        print(name,a['step'],a['side'],a['row'],max(a['change']),a['length'],max(a['edges']),flush=True)

def gallery():
    dest=room/'loads307'
    labels={'chr_atk_bow_arc':'射箭 · 弧線','chr_atk_bow_cone':'射箭 · 扇形','chr_atk_axe_1h_dash':'單手斧 · 衝刺','chr_atk_boomerang_catch':'迴旋鏢 · 接取'}
    out=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>雨森 · 袖布橫向伸長</title><style>body{background:#101923;color:#dae4ea;font:16px system-ui;margin:3vw}section{overflow:auto}table{border-collapse:collapse}th,td{padding:7px;text-align:center;border-bottom:1px solid #314254}th{white-space:nowrap}img{width:clamp(156px,13vw,320px);display:block}strong,a{color:#8edecc}tr.peak{background:#254643}small{display:block;font-weight:400}</style>
<h1>雨森 · 袖布橫向伸長</h1><p>307 版原裝穿著。各動作取起始、伸長峰值前後及結尾共五個姿勢。綠底標出峰值，點選圖片可放大。左右依角色自身方向。</p>
<p>數值為同一排布料相對於原裁片增加的寬度。穿著照使用固定鏡頭，單袖照跟隨袖布轉動。畫面為抽樣，尚未完成動態驗收。</p>
<a href="../partialSlip/status.html">查看共用滑動測試</a>''']
    for name,label in labels.items():
        data=json.loads((dest/name/'loads.json').read_bytes())
        peak=max(data,key=lambda a:max(a['change']))
        out.append(f'<h2>{label}</h2><section><table><tr><th>影格</th><th>正面</th><th>側面</th><th>背面</th><th>斜面</th><th>右袖</th><th>左袖</th></tr>')
        for j in sorted({x['step'] for x in data}):
            p=max((x for x in data if x['step']==j),key=lambda a:max(a['change']))
            side='右' if p['side']=='Right' else '左'
            delta=max(p['change'])
            cls='peak' if peak==p else ''
            out.append(f'<tr class="{cls}"><th>{j}<small>{side}袖 · 排號 {p["row"]}</small><strong>+{delta:.2f} mm</strong><small>+{100*delta/p["length"]:.1f}%</small></th>')
            for k in range(6):
                path=f'{name}/{j}_{k}.jpg'
                assert (dest/path).is_file()
                out.append(f'<td><a href="{path}"><img loading="lazy" src="{path}" alt="{label} {j}"></a></td>')
            out.append('</tr>')
        out.append('</table></section>')
    (dest/'index.html').write_text(''.join(out)+'</html>',encoding='utf8')

if __name__=='__main__':
    clips=baseline()
    for i in (9,10,0,7):
        sample(clips[i])
    gallery()
