"""Build a local before/after review from verified mounted captures."""

import json
import argparse
from resume_amemori import ROOT

parser = argparse.ArgumentParser()
parser.add_argument("--study", type=int, choices=[91, 92, 110, 111, 112], default=91)
version = parser.parse_args().study
room = ROOT / f"rain82silk{version}"
candidate = "third" if version == 91 else "check"
data = json.loads((room / candidate / "comparison.json").read_bytes())
hits = json.loads((room / candidate / "contacts.json").read_bytes())
page = """<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>雨森｜袖布動態比較</title>
<style>
body{margin:3vh auto;padding:0 14px;max-width:800px;background:#151720;color:#faf4eb;font:16px/1.6 system-ui}
h1{font-size:24px;margin:0}small,footer{color:#bac1d0}select,a{font:inherit;background:#292e3c;color:inherit;border:1px solid #525769;border-radius:6px;padding:6px;margin:6px 6px 6px 0}
main{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:10px 0}figure{margin:0;background:black;text-align:center;border-radius:10px;overflow:hidden}figcaption{padding:5px;background:#303342}figure:last-child figcaption{background:#1a574d}
img{width:100%;max-width:360px;display:block;margin:auto}table{width:100%;border-collapse:collapse}td,th{text-align:right;padding:5px;border-bottom:1px solid #404557}td:first-child,th:first-child{text-align:left}p{color:#ffcf95}footer{font-size:14px}
</style>
<h1>雨森 · 袖布動態比較</h1>
<small>預設服裝與背包　／　Body 84　／　本機測試版</small>
<div><select id="pose" aria-label="動作與取樣">
<option value="chr_craft_forge24">鍛造 · 中段</option>
<option value="chr_craft_forge0">鍛造 · 起始</option>
<option value="chr_climb_move15">攀爬移動 · 中段</option>
<option value="chr_climb_move0">攀爬移動 · 起始</option>
<option value="chr_climb_idle30">攀爬停留 · 中段</option>
<option value="chr_climb_idle0">攀爬停留 · 起始</option>
</select><select id="angle" aria-label="視角"><option>正面</option><option>背面</option><option>側面</option></select>
<a id="live">播放動作 ↗</a></div>
<main><figure><figcaption>原版 · BEFORE</figcaption><img alt="原版袖布"></figure><figure><figcaption>調整後 · AFTER</figcaption><img alt="調整後袖布"></figure></main>
<table><thead><tr><th>整段動作的取樣結果</th><th>BEFORE</th><th>AFTER</th></tr></thead><tbody></tbody></table>
<p id="warning"></p><footer>面積以原裁片為基準，包含摺疊處。水平偏移和下落距離從袖口第 10 排量至第 40 排。相交數來自每段 4 個姿勢的三角形配對，包含內裡，不含滾邊。數值無法判定畫面是否可接受。</footer>
<script>
const results=METRICS,pose=document.querySelector('#pose'),angle=document.querySelector('#angle');
function update(){
 const clip=pose.value.replace(/[0-9]+$/,'');
 document.querySelectorAll('img').forEach((img,i)=>img.src=(i?'CANDIDATE':'base')+'/'+pose.value+'_'+angle.selectedIndex+'.jpg');
 document.querySelector('#live').href='http://127.0.0.1:PORT/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait='+clip.slice(4);
 const m=results[clip];
 document.querySelector('tbody').innerHTML=m.rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('');
 document.querySelector('#warning').textContent=m.warning;
}
angle.onchange=pose.onchange=update;update()
</script></html>"""
page = (
    page.replace("BEFORE", str(105 if version >= 110 else version - 1))
    .replace("AFTER", str(version))
    .replace("PORT", str(18801 + version))
    .replace("CANDIDATE", candidate)
)
metrics = {}
for clip, result in data.items():
    rows = result["rows"]
    values = []
    for label, field, scale, unit, fn in [
        ("下半片平均面積", "bands", 100, "%", sum),
        ("下半片最大面積", "bands", 100, "%", max),
        ("平均第 99 百分位邊長比", "strain", 1, "×", sum),
        ("局部最大邊長比", "maxEdge", 1, "×", max),
        ("袖口平均水平偏移", "lateral", 100, " cm", sum),
        ("袖口平均下落", "drop", 100, " cm", sum),
    ]:
        line = [label]
        for version in ("old", "new"):
            items = [r[version][field] for r in rows]
            if field == "bands":
                items = [x[1] for x in items]
            if field == "strain":
                items = [x[2] for x in items]
            x = fn(items) * scale / (len(items) if fn == sum else 1)
            line.append(f"{x:.2f}{unit}")
        values.append(line)
    count = hits["counts"][clip]
    for key, label in [
        ("self", "同片相交"),
        ("opposite", "袖片之間相交"),
        ("separate", "袖片之間相交（排除共用縫點）"),
        ("Knife pleat", "袖布與裙褶相交"),
    ]:
        if key in count:
            values.append([label, *count[key][:2]])
    new = sum(c[3] for k, c in count.items() if k != "separate")
    metrics[clip] = dict(
        rows=values, warning=f"仍有交疊。新增相交的姿勢與布片組合共 {new} 筆。"
    )
(room / "review.html").write_text(
    page.replace("METRICS", json.dumps(metrics)), encoding="utf8"
)
print(metrics)
