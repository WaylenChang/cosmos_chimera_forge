"""Browser comparison of the original and elevated-contact clips."""
from cloth188 import room
from cloth187 import room as base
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
    relative(base,room,'bowShots',16)
    pairs=[]
    for d in [base,room]:
        folder=d/'bowShots'
        for k in ['served.json','mount.json']:
            assert load(folder,k)==load(d/'challenge',k)
        samples=load(folder,'result.json')['results']
        assert len(samples)==5
        pairs.append(samples)
        print(d.name,captured_hits(folder))
    out='<h2>拉弓 · 第 10 至 14 步</h2><p>每組上排為 187 版，下排為 188 版。<a href="bowShots/movement.json">扣除上臂移動的位移比較</a></p>'
    changes={}
    for a,b in zip(*pairs,strict=True):
        assert a['motion']==b['motion'] and a['body']==b['body']
        shift=np.array([np.linalg.norm(np.array(x['points'])-y['points'],axis=1) for x,y in zip(a['panels'],b['panels'],strict=True)])*1000
        changes[a['motion']]=shift.max(axis=1).tolist()
        out+=f"<h3>{a['motion']} · 最大位置差 {shift.max():.3f} mm</h3>"
        for d,row in [(base,a),(room,b)]:
            out+=f'<b>{d.name[-3:]}</b><section>'
            assert len(row['pictures'])==3
            for i,pic in enumerate(row['pictures']):
                assert pic.startswith('data:image/jpeg;base64,')
                name=f"{d.name[-3:]}_{row['motion']}_{i}.jpg"
                (room/'bowShots'/name).write_bytes(base64.b64decode(pic.split(',')[1]))
                out+=f'<img src="{pic}" alt="{name}">'
            out+='</section>'
    print(changes)
    (room/'bowShots/shifts.json').write_text(json.dumps(changes,indent=2))
    return out


def main():
    html="""<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>雨森 188 · 連續布料檢查</title><style>body{background:#141e28;color:#edf3f8;font:16px/1.65 system-ui;max-width:1160px;margin:2rem auto;padding:0 2%}td,th{padding:6px 10px;text-align:right;border-bottom:1px solid #435263}section{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}img{width:100%}h2,a,b{color:#ffd991}article{overflow:auto}h2{margin-top:2rem}table{border-collapse:collapse;white-space:nowrap}</style>
<h1>雨森 188 · 連續布料檢查</h1><p>155 版模型與預設裝備。離線以每秒 30 個時間點取樣，逐步檢查兩側手臂與袖布內外層。這批檢查未涵蓋全部動作、轉場、其他衣物接觸與即時效能。</p>"""
    summary=[]
    for key,title in [('challenge','拉弓、游泳、後滾 · 84 個姿勢'),('faces','甩索、跑步、拾取 · 78 個姿勢')]:
        movement(base/key,room/key)
        regressions(key)
        html+=f'<h2>{title}</h2><article><table><tr><th>動作</th><th>版號</th><th>穿臂姿勢</th><th>縱向 mm</th><th>橫向 mm</th><th>面積偏差 %</th><th>薄點</th><th>投影反向</th><th>內外朝向相反</th></tr>'
        for group in zip(*(measure(d,key) for d in [base,room]),strict=True):
            for r in group:
                summary.append(r)
                print(r['version'],r['clip'],r['hitFrames'],r['warp'],r['width'],r['thin'])
                html+=f"""<tr><td>{r['clip']}</td><td>{r['version']}</td><td>{r['hitFrames']}</td><td>{r['warp']:.3f}</td><td>{r['width']:.2f}</td><td>{r['area']:.2f}</td><td>{r['thin']}</td><td>{r['reversed']}</td><td>{r['opposed']}</td></tr>"""
        html+=f'</table></article><p>列出各動作最大絕對誤差。薄點為投影厚度低於配對距離一半的三角形，包含反向。<a href="{key}/worse.json">逐片退步紀錄</a></p>'
    (room/'comparison.json').write_text(json.dumps(summary,indent=2))

    html+='<h2>驗收限制</h2><p>第 12 步右肩下方依然有擠皺。第 0 片新增 22 個投影薄點、6 個反向和 8 個內外朝向相反的三角形。配對點距離不能代表垂直於布面的實際厚度。游泳第 25 步橫向仍多出約 154 毫米。</p><p>五個拉弓姿勢的 Node 重算與瀏覽器最大差異 0.001745 毫米，超過 0.00001 毫米門檻。畫面與表格使用瀏覽器實測值。</p>'
    html+=gallery()
    (room/'review.html').write_text(html+'</html>',encoding='utf8')


if __name__=='__main__':main()
