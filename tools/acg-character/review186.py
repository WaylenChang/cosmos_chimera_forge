"""Browser comparison of the original and elevated-contact clips."""
from cloth186 import room
from cloth185 import room as first, base
from paired166 import paired
from relative185 import compare as relative
from compare185 import compare as movement
from review167 import load,digest
import base64,json,subprocess
from pathlib import Path
import numpy as np


def captured_hits(folder):
    source=Path(__file__).with_name("surface166.cjs").read_text()
    source=source[:source.index("  const frame=state.grid")]+source[source.index("  hits.push(test"):]
    source=source.replace('state=sample.material.find(m=>m.side===panel.side)','state=true')
    source=source[:source.index(" console.log(sample.motion")]+'}console.log(JSON.stringify(totals));'
    rows=json.loads(subprocess.check_output(['node','-',folder/'result.json'],input=source.encode()))
    return {motion:hits for motion,_,hits in rows}



def series(d,key):
    samples=load(d/key,'result.json')
    assert len(samples)==3 and sum(len(s['rows']) for s in samples)==(84 if key=='challenge' else 78)
    return samples


def measure(d,key):
    data=series(d,key)
    for c in data:
        summary=load(d/key,'audit.json')[c['name']]
        frames=c['rows']
        faces=[w for r in frames for w in r['walls']]
        assert len(faces)==len(frames)*4 and all(w['count']==4480 for w in faces)
        yield dict(clip=c['name'],version=d.name[-3:],samples=len(frames),
          hitFrames=summary['affected'],armHits=sum(len(h) for r in frames for h in r['hits']),
          warp=summary['peaks']['length'][0],width=summary['peaks']['width'][0],
          gap=summary['peaks']['thickness'][0],area=max(abs(w['areaPct']) for w in faces),
          thin=sum(w['thin'] for w in faces),reversed=sum(w['reversed'] for w in faces),
          opposed=sum(w['opposed'] for w in faces),fit=summary['medianFitMs'])


def regressions(key):
    changed=[]
    for a,b in zip(series(base,key),series(room,key),strict=True):
        for i,(x,y) in enumerate(zip(a['rows'],b['rows'],strict=True)):
            assert x['t']==y['t'] and x['bottoms'].keys()==y['bottoms'].keys()
            for part,(length,gap,n) in y['bottoms'].items():
                if n!=x['bottoms'][part][2] or length>.01 or gap>.001:raise ValueError((part,i,length,gap))
            for j,(p,q) in enumerate(zip(x['walls'],y['walls'],strict=True)):
                delta={k:abs(q[k])-abs(p[k]) for k in ['areaPct','thin','reversed','opposed'] if abs(q[k])>abs(p[k])+1e-6}
                if delta:changed.append(dict(motion=a['name'],step=i,panel=j,worse=delta))
    (room/key/'worse.json').write_text(json.dumps(changed,indent=2))
    print(key,{k:sum(k in r['worse'] for r in changed) for k in ['areaPct','thin','reversed','opposed']})


def gallery():
    relative(base,room)
    relative(base,room,"reversal",44)
    rows=[]
    for d in (base,room):
        folder=d/'contactShots'
        assert load(folder,'served.json')==load(d/'challenge','served.json')
        assert load(folder,'mount.json')==load(d/'challenge','mount.json')
        samples=load(folder,'result.json')['results']
        assert len(samples)==12
        extra=load(d/'reversal','result.json')['results']
        assert len(extra)==14 and load(d/'reversal','served.json')==load(d/'challenge','served.json')
        checks={key:captured_hits(d/key) for key in ['contactShots','reversal']}
        differences={}
        combined={sample['motion']:sample for sample in samples}
        for item in extra:
            if item['motion'] in combined:
                ref=combined[item['motion']]
                assert ref['body']==item['body']
                delta=np.array([np.linalg.norm(np.array(p['points'])-q['points'],axis=1) for p,q in zip(ref['panels'],item['panels'],strict=True)])*1000
                differences[item['motion']]=dict(peakMm=float(delta.max()),outerMm=float(delta[:,:2337].max()),index=list(map(int,np.unravel_index(delta.argmax(),delta.shape))))
            combined[item['motion']]=item
        (d/'reversal/repeat.json').write_text(json.dumps(dict(gaps=differences,contacts=checks),indent=2))
        print('repeat',d.name,max((v['peakMm'],k) for k,v in differences.items()),[(key,sum(sum(x) for x in hits.values())) for key,hits in checks.items()])
        rows.append([combined[name] for name in sorted(combined)])
    out='<p>兩次取樣的前置動作長度不同，即使同一姿勢的手臂表面完全相同，布面仍有差異，未通過重播一致性。<a href="reversal/repeat.json">位置與穿臂複查</a></p>'
    for a,b in zip(*rows,strict=True):
        assert a['motion']==b['motion'] and a['body']==b['body']
        out+=f"<h3>{a['motion']}</h3>"
        for d,row in [(base,a),(room,b)]:
            out+=f'<b>{d.name[-3:]}</b><section>'
            for index,picture in enumerate(row['pictures']):
                assert picture.startswith('data:image/jpeg;base64,')
                name=f"{row['motion']}_{index}.jpg"
                (d/'reversal'/name).write_bytes(base64.b64decode(picture.partition(',')[2]))
                out+=f'<img loading="lazy" src="{picture}" alt="{row["motion"]}">'
            out+='</section>'
    return out


def main():
    html="""<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>雨森 186 · 連續布料檢查</title><style>body{background:#141e28;color:#edf3f8;font:16px/1.65 system-ui;max-width:1160px;margin:2rem auto;padding:0 2%}td,th{padding:6px 10px;text-align:right;border-bottom:1px solid #435263}section{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}img{width:100%}h2,a,b{color:#ffd991}article{overflow:auto}h2{margin-top:2rem}table{border-collapse:collapse;white-space:nowrap}</style>
<h1>雨森 186 · 連續布料檢查</h1><p>155 版模型與預設裝備。以每秒 30 個時間點播放，逐步檢查兩側手臂與袖布內外層。這批檢查未涵蓋全部動作、轉場、其他衣物接觸與即時效能。</p>"""
    summary=[]
    for key,title in [('challenge','拉弓、游泳、後滾 · 84 個姿勢'),('faces','甩索、跑步、拾取 · 78 個姿勢')]:
        paired(base/key,room/key)
        regressions(key)
        html+=f'<h2>{title}</h2><article><table><tr><th>動作</th><th>版號</th><th>穿臂姿勢</th><th>縱向 mm</th><th>橫向 mm</th><th>面積偏差 %</th><th>薄點</th><th>投影反向</th><th>內外朝向相反</th></tr>'
        for group in zip(*(measure(d,key) for d in [base,first,room]),strict=True):
            for r in group:
                summary.append(r)
                print(r['version'],r['clip'],r['hitFrames'],r['warp'],r['width'],r['thin'])
                html+=f"""<tr><td>{r['clip']}</td><td>{r['version']}</td><td>{r['hitFrames']}</td><td>{r['warp']:.3f}</td><td>{r['width']:.2f}</td><td>{r['area']:.2f}</td><td>{r['thin']}</td><td>{r['reversed']}</td><td>{r['opposed']}</td></tr>"""
        html+=f'</table></article><p>列出各動作最大絕對誤差。薄點為投影厚度低於配對距離一半的三角形，包含反向。<a href="{key}/worse.json">逐片退步紀錄</a></p>'
    (room/'comparison.json').write_text(json.dumps(summary,indent=2))
    travel=movement(base/'travel',room/'challenge')
    html+='<h2>游泳 · 相鄰時間點位移</h2><p>單位為毫米。以整片袖布頂點位移的均方根比較，取當步最大的一片。包含角色本身移動。<a href="reversal/movement.json">扣除上臂剛體移動後的取樣</a></p><p>第 17 和 22 步仍有突然位移。後滾最後一步的世界座標位移約 3.53 公尺，三版相同。拉弓仍有長度誤差，這些結果未達驗收。</p><table><tr><th>步數</th><th>183</th><th>185</th><th>186</th></tr>'
    sets=[load(folder,'result.json')[1] for folder in (base/'travel',first/'challenge',room/'challenge')]
    for i in range(1,36):
        values=[max(w['travel']['rms'] for w in c['rows'][i]['walls']) for c in sets]
        html+=f'<tr><td>{i}</td>'+''.join(f'<td>{v:.1f}</td>' for v in values)+'</tr>'
    html+='</table><h2>原有穿臂姿勢與游泳進出接觸前後</h2>'+gallery()
    (room/'review.html').write_text(html+'</html>',encoding='utf8')


if __name__=='__main__':main()
