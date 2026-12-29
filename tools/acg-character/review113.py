"""Local inspection of the 113 capture, including every sampled action."""

import json
import sys
from html import escape
from resume_amemori import ROOT

swing = "--swing" in sys.argv
room = ROOT / ("rain82silk114" if swing else "rain82silk113")
candidate = "trial" if swing else "check"


def read(file):
    return json.loads((room / file).read_bytes())


summary = read("scan114/summary.json" if swing else "scan113/summary.json")
hits = read(candidate + "/contacts.json")["counts"]
metrics = read(candidate + "/metrics.json")
before, after = [read(f"{key}/result.json")["pictures"] for key in ("base", candidate)]
assert before.keys() == after.keys()
page = """<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>雨森｜袖襬測試 113</title>
<style>
body{max-width:900px;margin:auto;padding:24px;background:#101820;color:#f2efea;font:16px/1.65 system-ui}
a,small{color:#90dcca}h1,h2{margin-bottom:6px}p{color:#c2cdda}
select,input{font:inherit;color:inherit;background:#1e303f;padding:6px;border:1px solid #546575;border-radius:6px}
main{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}
figure{margin:0;text-align:center;background:black}img{display:block;width:100%;max-width:360px;margin:auto}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:right;border-bottom:1px solid #324452;padding:6px}td:first-child,th:first-child{text-align:left;overflow-wrap:anywhere}
section{overflow:auto}em{font-style:normal;color:#ffc896}b{color:#90dcca}
</style><small>AMEMORI　 /　 BODY 84　 /　 105 → 113</small>
<h1>雨森・袖襬受力比較</h1>
<a href="http://127.0.0.1:18914/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=run">開啟試衣間</a>　·　<a href="../rain82silk112/review.html">鍛造與攀爬測試 112</a>
<p>預設服裝與背包。局部試作，尚未採用。畫面為相同姿勢與鏡位的取樣。</p>
<select id="pose">"""
labels = {"chr_run": "跑步", "chr_mine_pick": "採礦", "chr_revive_ally": "救援"}
for key in before:
    name = key.rstrip("0123456789")
    page += f'<option value="{key}">{labels[name]} · {"起始" if key == name + "0" else "中段"}</option>'
page += """</select> <select id="angle"><option>正面</option><option>背面</option><option>側面</option></select>
<main><figure>105 原版<img alt="原版"></figure><figure>113 試作<img alt="試作"></figure></main>
<h2>三段動作的接觸變化</h2><p>各取四個姿勢，計算三角形相交對數。括號內依序為惡化與新增的布片姿勢組合數。排除共用縫點後的數字另列，不重複加總。未涵蓋完整皮膚、道具及連續碰撞。</p>
<section><table><tr><th>接觸對象</th><th>跑步</th><th>採礦</th><th>救援</th></tr>"""
for key, label in [
    ("self", "同片"),
    ("opposite", "袖片之間"),
    ("separate", "排除共用縫點"),
    ("Knife pleat", "裙褶"),
    ("Kosode", "小袖"),
    ("Shoulder strap", "肩帶"),
    ("Strap pad", "肩墊"),
    ("Fingerless glove", "手套"),
]:
    page += f"<tr><td>{label}</td>"
    for name in labels:
        a, b, w, n = hits[name].get(key, [0] * 4)
        page += f"<td>{a} → {b} ({w}/{n})</td>"
    page += "</tr>"
page += """</table></section><h2>159 段動作的袖襬拉伸</h2>
<p>每段取四個時間點、四片袖布。以原裁片邊長為 1，列出每片第 99 百分位的平均值及所有取樣的最大值。末欄列出兩項各自惡化的取樣數。這是離散姿勢篩查，未涵蓋轉場。</p>
<input placeholder="搜尋動作，例如 mine" id="search">
<section><table><thead><tr><th>動作</th><th>平均 P99</th><th>最大值</th><th>惡化</th></tr></thead><tbody id="rows">"""
for name, (a, b, c, d, w, n) in sorted(summary.items(), key=lambda item: -item[1][1]):
    page += f"<tr><td>{escape(name)}</td><td>{a:.3f} → {b:.3f}</td><td>{c:.3f} → {d:.3f}</td><td>{w} / {n}</td></tr>"
page += (
    "</tbody></table></section><script>const pics="
    + json.dumps([before, after])
    + """;
const pose=document.querySelector('#pose'),angle=document.querySelector('#angle');
function render(){document.querySelectorAll('img').forEach((img,i)=>img.src=pics[i][pose.value][angle.selectedIndex])}
pose.onchange=angle.onchange=render;render();
document.querySelector('#search').oninput=e=>document.querySelectorAll('#rows tr').forEach(r=>r.hidden=!r.cells[0].textContent.includes(e.target.value.toLowerCase()));
</script></html>"""
)
if swing:
    page = (
        page.replace("18914/", "18915/")
        .replace("105 → 113", "105 → 114")
        .replace("測試 113", "測試 114")
        .replace("113 試作", "114 試作")
    )
    table = "<h2>袖口下垂與擺動</h2><p>下垂量為袖口支撐點與自由端的垂直距離。負值表示末端高於支撐點。速度為袖片取樣點的世界座標均方根速度相對原版的比例。</p><table><tr><th>動作</th><th>平均下垂 cm</th><th>最小下垂 cm</th><th>速度比</th></tr>"
    for name, (a, b, m) in metrics.items():
        table += f"<tr><td>{labels[name]}</td>"
        for key in ["meanDrop", "minDrop"]:
            table += f"<td>{a[key] * 100:.1f} → {b[key] * 100:.1f}</td>"
        table += f"""<td>{m["speed"]:.1%}</td></tr>"""
    page = page.replace("</main>", "</main>" + table + "</table>")
(room / "review.html").write_text(page, encoding="utf8")
