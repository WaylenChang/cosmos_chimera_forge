"""Render an offline comparison from the paired action audit."""

import sys
import json
from silk115 import dst, clips
from html import escape

room = dst if len(sys.argv) == 1 else dst.with_name("rain82silk" + sys.argv[1])
version = int(room.name[-3:])
names = dict(
    zip(
        clips,
        ["跑步", "採礦", "救援", "待機", "長待機", "走路", "交談待機", "拾取"],
        strict=True,
    )
)


def read(p):
    return json.loads(p.read_bytes())


metrics = read(room / "metrics.json")
counts = read(room / "contacts.json")["counts"]
baseline = sys.argv[2] if len(sys.argv) > 2 else "114"
control = (
    dst / "base"
    if baseline == "114"
    else room.parent / f"rain82silk{int(baseline)}/check"
)
pics = [read(p / "result.json")["pictures"] for p in [control, room / "check"]]
assert pics[0].keys() == pics[1].keys()
page = """<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>雨森｜袖襬動態與接觸</title>
<style>
body{max-width:920px;margin:24px auto;padding:0 16px 48px;background:#111822;color:#f7f1eb;font:16px/1.65 system-ui}
header{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap}a,small,b{color:#89dec9}h1,h2{margin:12px 0 4px}p{color:#bfccda}
select,input{font:inherit;background:#233342;color:white;border:1px solid #516779;border-radius:6px;padding:5px;margin-right:8px}
main{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:14px 0}figure{background:black;text-align:center;margin:0}
figcaption{background:#253141;padding:4px}figure+figure figcaption{background:#17574c}img{display:block;width:100%;max-width:400px;margin:auto}
section{overflow:auto}table{font-variant-numeric:tabular-nums;width:100%;border-collapse:collapse}
td,th{border-bottom:1px solid #354456;padding:6px;text-align:right;white-space:nowrap}td:first-child,th:first-child{text-align:left}
em{color:#ffb890;font-style:normal}summary{cursor:pointer}details{margin-top:16px}
</style><header><small>AMEMORI　 /　 114 → VERSION　 /　預設服裝與背包</small>
<a href="http://127.0.0.1:PORT/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk">開啟試衣間 ↗</a></header>
<h1>雨森・袖襬垂墜與交疊</h1>
<p>本機試作，尚未採用。選擇動作查看同一姿勢與鏡位。橘色表示相交或拉伸增加。</p>
<select id="clip">"""
for key in pics[0]:
    name = key.rstrip("0123456789")
    page += f'<option value="{key}">{names[name]} · {"起始" if key == name + "0" else "中段"}</option>'
page += """</select><select id="angle"><option>正面</option><option>背面</option><option>側面</option></select>
<main><figure><figcaption>114</figcaption><img alt="調整前"></figure><figure><figcaption>VERSION</figcaption><img alt="調整後"></figure></main>
<h2>袖口與布片運動</h2>
<p>每段以約 30 Hz 取樣至循環後。下垂量為袖口支撐點到自由端的垂直距離，速度比為袖片取樣點在世界座標中的均方根速度相對 114 版的比例。邊長比以裁片為基準，P99 為每片第 99 百分位的平均值。</p>
<section><table><tr><th>動作</th><th>幀數</th><th>平均下垂 cm</th><th>速度比</th><th>整片 P99</th><th>最大邊長比</th></tr>"""


def pair(a, b, fmt=".2f", warn=True):
    tag = "em" if warn and b > a + 1e-6 else "span"
    return f"<{tag}>{a:{fmt}} → {b:{fmt}}</{tag}>"


for name, (a, b, m) in metrics.items():
    page += f"""<tr><td>{names[name]}</td><td>{a["frames"]}</td><td>{pair(a["drop"] * 100, b["drop"] * 100, ".2f", False)}</td><td>{m["speed"]:.1%}</td><td>{pair(a["strain"][2], b["strain"][2])}</td><td>{pair(a["peak"], b["peak"])}</td></tr>"""
page += """</table></section><h2>袖布相交</h2><p>每段各取四個姿勢。數字為三角形相交對數，括號為惡化／新增的布片與姿勢組合數。排除共用縫點欄是袖片之間的子集。未驗證完整皮膚、道具、滾邊與連續碰撞。</p>"""
for group in [
    [
        ("self", "同片含內裡"),
        ("opposite", "袖片之間"),
        ("separate", "排除共用縫點"),
        ("Knife pleat", "裙褶"),
    ],
    [
        ("Kosode", "小袖"),
        ("Shoulder strap", "肩帶"),
        ("Strap pad", "肩墊"),
        ("Fingerless glove", "手套"),
    ],
]:
    page += (
        "<section><table><tr><th>動作</th>"
        + "".join(f"<th>{label}</th>" for k, label in group)
        + "</tr>"
    )
    for name in clips:
        page += f"<tr><td>{names[name]}</td>"
        for k, label in group:
            a, b, w, n = counts[name].get(k, [0] * 4)
            page += f"<td>{pair(a, b, 'd')} ({w}/{n})</td>"
        page += "</tr>"
    page += "</table></section>"
if (room / "summary.json").exists():
    page += """<h2>159 段動作的袖襬拉伸</h2><p>每段四個時點，僅比較袖襬區域。依相對 114 版的退步幅度排序。</p><input placeholder="搜尋動作" id="search"><section><table><thead><tr><th>動作</th><th>105 P99</th><th>114 → VERSION P99</th><th>最大邊長比</th></tr></thead><tbody id="rows">"""
    for name, (h, a, b, c, d, *rest) in sorted(
        read(room / "summary.json").items(), key=lambda x: x[1][1] - x[1][2]
    ):
        page += f"<tr><td>{escape(name)}</td><td>{h:.3f}</td><td>{pair(a, b, '.3f')}</td><td>{pair(c, d, '.3f')}</td></tr>"
    page += "</tbody></table></section>"
page = (
    page.replace("114", baseline)
    .replace("VERSION", str(version))
    .replace("PORT", str(18801 + version))
)
page += (
    "<script>const pics="
    + json.dumps(pics)
    + """;
const clip=document.querySelector('#clip'),angle=document.querySelector('#angle');
clip.value='chr_mine_pick17';
function render(){document.querySelectorAll('img').forEach((img,i)=>img.src=pics[i][clip.value][angle.selectedIndex])}
clip.onchange=angle.onchange=render;render();
document.querySelector('#search')?.addEventListener('input',e=>document.querySelectorAll('#rows tr').forEach(r=>r.hidden=!r.cells[0].textContent.includes(e.target.value.toLowerCase())));
</script></html>"""
)
(room / "review.html").write_text(page, encoding="utf8")
