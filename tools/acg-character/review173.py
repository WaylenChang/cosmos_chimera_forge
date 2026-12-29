"""Publish per-step triangle diagnostics alongside the independent captures."""
from faces173 import audit,room,base,load
from cloth171 import room as first
from review172 import report


def build(room=room,base=base,first=first):
    diff=audit(room,base)
    report(room,first,base,"faces","faces")
    page=room/'review.html'
    html=page.read_text(encoding="utf8")
    counts={"opposed":"內外層朝向相反","reversed":"內襯投影反向","thin":"投影厚度不足一半"}
    rows=[]
    for key,name in counts.items():
        r=diff[key]
        rows.append(f'<tr><td>{name}</td><td>{r["before"]:,}</td><td>{r["after"]:,}</td><td>{len(r["worse"])}</td></tr>')
    x,y=base.name[-3:],room.name[-3:]
    def stats(d):
        records=load(d/'faces','result.json')
        peak=max(abs(w['areaPct']) for clip in records for r in clip['rows'] for w in r['walls'])
        changed=len(load(d/'faces','capture_drift.json'))
        return f"{d.name[-3:]} 版最大面積偏差 {peak:.2f}%，與獨立截圖重播有差異的袖面共 {changed} 片次。"
    section=f"""<h2>78 個連續姿勢 · 內外層檢查</h2>
<p>每版 312 片次、1,397,760 個三角形樣本。相鄰時間可能重複量到同一片布。反向包含在厚度不足一半的計數中。下表與截圖重播分開量測。</p>
<table><tr><th>指標</th><th>{x}</th><th>{y}</th><th>惡化片次</th></tr>"""+"".join(rows)+f"""</table>
<p>按模型實際三角形計算，{stats(base)}{stats(room)}上表的歷史量測使用另一條對角線。此比較限於十個截圖姿勢。</p>
<p><a href="faces/comparison.json">查看所有惡化片次</a>　<a href="../rain82cloth{x}/faces/capture_drift.json">{x} 重播差異</a>　<a href="faces/capture_drift.json">{y} 重播差異</a></p>"""
    page.write_text(html.replace("<h2>袖布內外層",section+"<h2>袖布內外層",1),encoding="utf8")


if __name__=="__main__":
    build()
