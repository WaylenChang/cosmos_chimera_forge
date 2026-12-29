"""Build the matched run review using only retained photos and summary measurements."""
from cloth242 import room
import json


def report():
    dest=room/'runViews'
    samples=json.loads((dest/'measures.json').read_bytes())
    measures=json.loads((room/'runningComparison.json').read_bytes())
    assert len(measures)==96 and len(samples)==6
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森 242 · 跑步袖布</title>
<style>body{background:#111923;color:#edf3fa;font:16px/1.55 system-ui;margin:24px auto;max-width:830px;padding:0 18px}
div{display:grid;grid-template-columns:1fr 1fr;gap:8px}img{width:100%}h2{border-top:1px solid #526478;padding-top:14px}a{color:#87d9eb}p{max-width:42em}</style>
<h1>雨森 242 · 跑步袖布</h1>
<p>同一段跑步共 24 步。左側為 238，右側為 242。表面沿橫向量測，最大長度偏差由 74.01 降為 53.69 毫米。縱向最大偏差 0.080 毫米。兩版皆未檢出袖布穿臂，既有薄點與翻面仍待處理。</p>
<p>下方位移指同一時刻兩版的頂點位置差。比較相鄰時間的變化時，第 1、21 步部分裁片的單步位移峰值增加，最多 0.324 毫米。</p>
<a href="../runningComparison.json">逐步量測</a> · <a href="../validation242/status.html">六動作測試</a>''']
    for sample in samples:
        j=sample['step']
        rows=[r for r in measures if r['step']==j]
        a,b=[max(r[k]['width'] for r in rows) for k in ['old','new']]
        page.append(f'<h2>第 {j} 步</h2><p>橫向最大偏差 {a:.2f} → {b:.2f} 毫米，兩版頂點最大位移 {max(sample["peakMM"]):.2f} 毫米。</p><div><b>238</b><b>242</b>')
        for camera in range(3):
            for v in [238,242]:
                pic=f'{v}_{j}_{camera}.jpg'
                assert (dest/pic).stat().st_size
                page.append(f'<img loading="lazy" alt="{v} 第 {j} 步 視角 {camera}" src="{pic}">')
        page.append('</div>')
    (dest/'index.html').write_text(''.join(page)+'</html>',encoding='utf8')


if __name__=='__main__':
    report()
