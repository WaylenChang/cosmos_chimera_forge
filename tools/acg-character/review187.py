"""Browser comparison of the original and elevated-contact clips."""
from cloth187 import room
from cloth186 import room as base
from cloth185 import room as first
from relative185 import compare as relative
from compare185 import compare as movement
from review167 import load
import base64,json
from review186 import captured_hits, measure, series
import numpy as np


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
    relative(base,room,"reversal",44)
    rows=[]
    for d in (base,room):
        for folder in ['transition','reversal']:
            for key in ['served.json','mount.json']:
                assert load(d/folder,key)==load(d/'challenge',key)
        samples=load(d/'transition','result.json')['results']
        assert len(samples)==12
        extra=load(d/'reversal','result.json')['results']
        assert len(extra)==14 and load(d/'reversal','served.json')==load(d/'challenge','served.json')
        checks={key:captured_hits(d/key) for key in ['transition','reversal']}
        differences={}
        combined={sample['motion']:sample for sample in samples}
        for item in extra:
            if item['motion'] in combined:
                ref=combined[item['motion']]
                assert ref['body']==item['body']
                delta=np.array([np.linalg.norm(np.array(p['points'])-q['points'],axis=1) for p,q in zip(ref['panels'],item['panels'],strict=True)])*1000
                differences[item['motion']]=dict(peakMm=float(delta.max()),outerMm=float(delta[:,:2337].max()),index=list(map(int,np.unravel_index(delta.argmax(),delta.shape))))
            combined[item['motion']]=item
        assert len(differences)==12
        if d==room:(d/'reversal/repeat.json').write_text(json.dumps(dict(gaps=differences,contacts=checks),indent=2))
        print('repeat',d.name,max((v['peakMm'],k) for k,v in differences.items()),[(key,sum(sum(x) for x in hits.values())) for key,hits in checks.items()])
        rows.append([combined[name] for name in sorted(combined)])
    drift=max(v['peakMm'] for v in differences.values())
    out=f'<p>前置後滾長度不同，游泳時手臂表面相同，187 版布面最大差異 {drift:.6f} 毫米。<a href="reversal/repeat.json">位置與穿臂複查</a></p>'
    tracks=load(room/'reversal','movement.json')
    out+='<h3>扣除上臂平移與旋轉後的袖布位移</h3><p>每一步取四片中最大的均方根值，單位為毫米。右欄列出比 186 版增加的薄點，按片號分列，未扣除其他地方減少的薄點。</p><table><tr><th>游泳步數</th><th>186</th><th>187</th><th>薄點增加</th></tr>'
    worse=load(room/'challenge','worse.json')
    for i in range(15,26):
        peaks=[max(tracks[d.name][f'chr_swim_move_{i}_{j}']['rms'] for j in range(4)) for d in (base,room)]
        thin='、'.join(f"第{w['panel']}片 +{w['worse']['thin']}" for w in worse if w['motion']=='chr_swim_move' and w['step']==i and 'thin' in w['worse'])
        out+=f'<tr><td>{i}</td><td>{peaks[0]:.2f}</td><td>{peaks[1]:.2f}</td><td>{thin or "—"}</td></tr>'
    out+='</table><p>短後滾與完整後滾的比較只涵蓋瀏覽器取樣。另以 Node 重算 187 版的 12 個姿勢，頂點最大誤差 0.5483 毫米，未通過一致性檢查。</p>'
    for a,b in zip(*rows,strict=True):
        assert a['motion']==b['motion'] and a['body']==b['body']
        out+=f"<h3>{a['motion']}</h3>"
        for d,row in [(base,a),(room,b)]:
            out+=f'<b>{d.name[-3:]}</b><section>'
            for index,picture in enumerate(row['pictures']):
                assert picture.startswith('data:image/jpeg;base64,')
                name=f"{row['motion']}_{index}.jpg"
                if d==room:(d/'reversal'/name).write_bytes(base64.b64decode(picture.partition(',')[2]))
                out+=f'<img loading="lazy" src="{picture}" alt="{row["motion"]}">'
            out+='</section>'
    return out


def main():
    html="""<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>雨森 187 · 連續布料檢查</title><style>body{background:#141e28;color:#edf3f8;font:16px/1.65 system-ui;max-width:1160px;margin:2rem auto;padding:0 2%}td,th{padding:6px 10px;text-align:right;border-bottom:1px solid #435263}section{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}img{width:100%}h2,a,b{color:#ffd991}article{overflow:auto}h2{margin-top:2rem}table{border-collapse:collapse;white-space:nowrap}</style>
<h1>雨森 187 · 連續布料檢查</h1><p>155 版模型與預設裝備。以每秒 30 個時間點播放，逐步檢查兩側手臂與袖布內外層。這批檢查未涵蓋全部動作、轉場、其他衣物接觸與即時效能。</p>"""
    summary=[]
    for key,title in [('challenge','拉弓、游泳、後滾 · 84 個姿勢'),('faces','甩索、跑步、拾取 · 78 個姿勢')]:
        movement(base/key,room/key)
        regressions(key)
        html+=f'<h2>{title}</h2><article><table><tr><th>動作</th><th>版號</th><th>穿臂姿勢</th><th>縱向 mm</th><th>橫向 mm</th><th>面積偏差 %</th><th>薄點</th><th>投影反向</th><th>內外朝向相反</th></tr>'
        for group in zip(*(measure(d,key) for d in [first,base,room]),strict=True):
            for r in group:
                summary.append(r)
                print(r['version'],r['clip'],r['hitFrames'],r['warp'],r['width'],r['thin'])
                html+=f"""<tr><td>{r['clip']}</td><td>{r['version']}</td><td>{r['hitFrames']}</td><td>{r['warp']:.3f}</td><td>{r['width']:.2f}</td><td>{r['area']:.2f}</td><td>{r['thin']}</td><td>{r['reversed']}</td><td>{r['opposed']}</td></tr>"""
        html+=f'</table></article><p>列出各動作最大絕對誤差。薄點為投影厚度低於配對距離一半的三角形，包含反向。<a href="{key}/worse.json">逐片退步紀錄</a></p>'
    (room/'comparison.json').write_text(json.dumps(summary,indent=2))

    html+='<h2>游泳 · 相鄰時間點位移</h2><p>單位為毫米。以整片袖布頂點位移的均方根比較，取當步最大的一片。包含角色本身移動。<a href="reversal/movement.json">扣除上臂剛體移動後的取樣</a></p><p>第 22 步的跳動減少，第 17 步仍有局部大幅移動。後滾最後一步的世界座標位移約 3.53 公尺，三版相同。拉弓仍有長度誤差，這些結果未達驗收。</p><table><tr><th>步數</th><th>185</th><th>186</th><th>187</th></tr>'
    sets=[load(folder,'result.json')[1] for folder in (first/'challenge',base/'challenge',room/'challenge')]
    for i in range(1,36):
        values=[max(w['travel']['rms'] for w in c['rows'][i]['walls']) for c in sets]
        html+=f'<tr><td>{i}</td>'+''.join(f'<td>{v:.1f}</td>' for v in values)+'</tr>'
    html+='</table><h2>後滾與游泳連續取樣</h2>'+gallery()
    (room/'review.html').write_text(html+'</html>',encoding='utf8')


if __name__=='__main__':main()
