"""Render the measured browser records independently of the strict Node parity check."""
from cloth183 import room
from cloth181 import room as base
from review175 import baseline
from review180 import compare
from review167 import load,digest
from local177 import local
import json,base64


def build(d=room,control=base):
    result=baseline(d,control,label='vs'+control.name[-3:],lower='lower')
    compare(control,d)
    samples={f.name[-3:]:local(f) for f in [control,d]}
    (d/'faces/local.json').write_text(json.dumps(samples,indent=2))
    page="""<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>雨森布料測試</title>
<style>body{background:#141e28;color:#f7f7f7;font:16px/1.65 system-ui;max-width:1150px;margin:2rem auto;padding:0 2%}
td,th{padding:6px 12px;text-align:right;border-bottom:1px solid #405164}table{border-collapse:collapse}
section{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}img{width:100%}h2,a,b{color:#ffd991}article{overflow:auto}h2{margin-top:2rem}</style>"""
    page+=f"""<h1>雨森 {d.name[-3:]} · 瀏覽器實測</h1><p>155 版模型，預設裝備。動作從頭至尾逐步重播。這些結果尚未通過離線重播一致性與即時播放驗收。</p>
<h2>甩索、跑步、拾取 · 78 個連續姿勢</h2>
<p>每版共 1,397,760 個外層三角形樣本，薄點包含反向投影。退步片次按四片袖布分別統計。</p>
<table><tr><th>項目</th><th>{control.name[-3:]}</th><th>{d.name[-3:]}</th><th>退步片次</th></tr>"""
    for key,title in [('opposed','內外層朝向相反'),('thin','投影厚度低於配對距離一半'),('reversed','投影反向'),('areaPct','整片面積最大偏差 %')]:
        r=result[key]
        page+=f"""<tr><td>{title}</td><td>{round(r['before'],3)}</td><td>{round(r['after'],3)}</td><td>{len(r['worse'])}</td></tr>"""
    page+='</table><p><a href="faces/edges.json">逐段量測</a>　<a href="faces/paired.json">穿臂比較</a>　<a href="faces/lower.json">下襬與腰繩差異</a></p>'
    edges=load(d/'faces','edges.json')
    for key,f in [('before',control),('after',d)]:
        mean=sum(row['localPct'] for row in samples[f.name[-3:]])/40
        count=sum(r[key]['overTwice'] for r in edges)
        page+=f"<p>{f.name[-3:]} 版十個取樣姿勢的平均局部面積偏差為 {mean:.2f}%，共 {count:,} 段布邊拉伸超過兩倍。</p>"
        print(f.name,mean,count)
    page+='<article>'
    for folder,n in [('surface',10),('lift',1)]:
        for f in [control,d]:
            assert digest(f/'studio.js')==load(f/folder,'served.json')['studio.js']
        captures=[load(f/folder,'result.json')['results'] for f in [control,d]]
        assert len(captures[0])==n
        for a,b in zip(*captures,strict=True):
            assert a['motion']==b['motion'] and a['body']==b['body']
            page+=f"<h2>{a['motion']}</h2>"
            for f,r in [(control,a),(d,b)]:
                page+=f'<b>{f.name[-3:]}</b><section>'
                for i,pic in enumerate(r['pictures']):
                    assert pic.startswith('data:image/jpeg;base64,')
                    page+=f'<img src="{pic}" loading="lazy" alt="{r["motion"]}">'
                    if f==d:(d/folder/f"{r['motion']}_{i}.jpg").write_bytes(base64.b64decode(pic.split(',')[1]))
                page+='</section>'
    (d/'review.html').write_text(page+'</article></html>',encoding='utf8')


if __name__=='__main__':build()
