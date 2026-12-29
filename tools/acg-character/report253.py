"""Compare the mounted mining hold of the four independent players."""
from cloth253 import room,base
import json


def report():
    folder=room/'hold253'
    baseline=json.loads((base/'hold242/hold.json').read_bytes())
    new=json.loads((folder/'hold.json').read_bytes())['result']
    other=json.loads((base.parent/'rain82cloth252/hold252/hold.json').read_bytes())['result']
    data={'155':baseline['155'],'242':baseline['242'],'252':other,'253':new}
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森採礦 · 袖布張力比較</title>
<style>body{font:16px/1.55 system-ui;color:#f1f6fa;background:#121c27;max-width:1280px;margin:auto;padding:20px}
table{width:100%}td,th{text-align:right;padding:6px;border-bottom:1px solid #364d62}
div{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}b{text-align:center;position:sticky;top:0;background:#1e3549}img{width:100%}summary{padding:20px 0;cursor:pointer;font-weight:bold;font-size:20px}</style>
<h1>雨森 · 採礦碰擊與停頓</h1>
<p>固定第 18 步的身體姿勢，布料持續解算至第 60 步。比較原版、共用解算器、重新分配橫向張力後的候選版。角度依右袖、左袖排列。</p>
<table><tr><th>版本</th><th>末端偏離鉛直</th><th>末段最大移動 mm</th><th>最大縱向誤差 mm</th><th>穿臂步數</th></tr>''']
    for name,r in data.items():
        assert len(r['steps'])==61
        a,b=r['steps'][-1]['angle']
        page.append(f'<tr><td>{name}</td><td>{a:.1f}° / {b:.1f}°</td><td>{r["endMotion"]:.3f}</td><td>{r["maxLengthError"]:.3f}</td><td>{len(r["hitSteps"])}</td></tr>')
    page.append('</table><p>253 版的三個採礦固定輸入樣本中，薄點與反向三角形增加。穿臂檢查和縱向長度不足以判定布面品質。</p>')
    for j in (18,24,60,15,20,28,34,45,0,8):
        page.append(f'<details {"open" if j in (18,60) else ""}><summary>第 {j} 步</summary><div><b>155</b><b>242</b><b>252</b><b>253</b>')
        for i in (0,1,2,3,4,5,6,7,8,9,10,11,12,13,14):
            for name in data:
                path=f'{name}_{j}_{i}.jpg'
                if name=='252':path='../../rain82cloth252/hold252/'+path
                elif name!='253':path='../../rain82cloth242/hold242/'+path
                assert (folder/path).is_file(),path
                page.append(f'<img loading="lazy" src="{path}" alt="{name} 版本 第 {j} 步 視角 {i}">')
        page.append('</div></details>')
    (folder/'index.html').write_text(''.join(page)+'</html>',encoding='utf8')


if __name__=='__main__':
    report()
