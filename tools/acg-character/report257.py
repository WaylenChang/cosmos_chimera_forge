"""Compare the mounted mining hold of the four independent players."""
from cloth257 import room,base
import json


def report():
    folder=room/'hold257'
    baseline=json.loads((base.parent/'rain82cloth242/hold242/hold.json').read_bytes())
    new=json.loads((folder/'hold.json').read_bytes())['result']
    other=json.loads((base.parent/'rain82cloth252/hold252/hold.json').read_bytes())['result']
    data={'155':baseline['155'],'252':other,'256':json.loads((base.parent/'rain82cloth256/hold256/hold.json').read_bytes())['result'],'257':new}
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森採礦 · 袖布張力比較</title>
<style>a{color:#8cdafc}body{font:16px/1.55 system-ui;color:#f1f6fa;background:#121c27;max-width:1280px;margin:auto;padding:20px}
table{width:100%}td,th{text-align:right;padding:6px;border-bottom:1px solid #364d62}
div{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}b{text-align:center;position:sticky;top:0;background:#1e3549}img{width:100%}summary{padding:20px 0;cursor:pointer;font-weight:bold;font-size:20px}</style>
<h1>雨森 · 採礦碰擊與停頓</h1>
<p>固定第 18 步的身體姿勢，布料持續解算至第 60 步。比較原版、共用解算器、重新分配橫向張力後的候選版。角度依右袖、左袖排列。</p>
<table><tr><th>版本</th><th>末端偏離鉛直</th><th>末段最大移動 mm</th><th>最大縱向誤差 mm</th><th>穿臂步數</th></tr>''']
    for name,r in data.items():
        assert len(r['steps'])==61
        a,b=r['steps'][-1]['angle']
        page.append(f'<tr><td>{name}</td><td>{a:.1f}° / {b:.1f}°</td><td>{r["endMotion"]:.3f}</td><td>{r["maxLengthError"]:.3f}</td><td>{len(r["hitSteps"])}</td></tr>')
    page.append('</table><p>固定鏡頭下，257 左袖滾邊比 252 連續，右袖下段遮擋比 256 增加。靠近上臂的布面仍比 155 皺。下表列出停住時各布片的遮擋站數，每片取 101 站，每站四個取樣點全被擋住才計入。這項量測無法判定是否穿布。</p><table><tr><th>版本</th><th>右袖兩片</th><th>左袖兩片</th></tr>')
    for name in data:
        tape=json.loads((base/f'openings{name}.json').read_bytes())
        if name!='155':
            assert tape['served']==json.loads((base.parent/f'rain82cloth{name}/hold{name}/hold.json').read_bytes())['served']
        page.append(f'<tr><td>{name}</td>')
        for side in ('right','left'):
            counts=[sum(all(k[0]!='visible' for k in r['eyes']) for r in panel) for panel in tape[side]]
            page.append(f'<td>{counts[0]} / {counts[1]}</td>')
        page.append('</tr>')
    page.append('</table><p><a href="../validation257/status.html">257 六動作檢查</a> · <a href="../../rain82cloth242/survey242/status.html">242 全動作進度</a></p><p>各步依序顯示穿著服裝、右袖、左袖及其他角度。點選步數可展開。</p>')
    for j in (18,24,60,15,20,28,34,45,0,8):
        page.append(f'<details {"open" if j in (18,60) else ""}><summary>第 {j} 步</summary><div><b>155</b><b>252</b><b>256</b><b>257</b>')
        for i in (0,1,2,3,4,5,6,7,8,9,10,11,12,13,14):
            for name in data:
                path=f'{name}_{j}_{i}.jpg'
                if name in ('252','256'):path=f'../../rain82cloth{name}/hold{name}/'+path
                elif name!='257':path='../../rain82cloth242/hold242/'+path
                assert (folder/path).is_file(),path
                page.append(f'<img loading="lazy" src="{path}" alt="{name} 版本 第 {j} 步 視角 {i}">')
        page.append('</div></details>')
    (folder/'index.html').write_text(''.join(page)+'</html>',encoding='utf8')


if __name__=='__main__':
    report()
