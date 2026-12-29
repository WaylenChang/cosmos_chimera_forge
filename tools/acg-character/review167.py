"""Report equal-time samples from the arm contact experiments."""

import json
from cloth167 import room, base, digest, ROOT
from paired166 import paired
from replay161 import replay


def load(folder, file):
    return json.loads((folder / file).read_bytes())


def main(room=room, base=base, old_key="axial", new_key="radii"):
    old_id = base.name[-3:]
    new_id = room.name[-3:]
    paired(base / old_key, room / new_key)
    page = [
        """<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>雨森 167 · 連續重播</title>
<style>body{background:#141e28;color:#f7f7f7;font:16px/1.65 system-ui;max-width:1120px;margin:3rem auto;padding:0 2%}
td,th{padding:6px 12px;text-align:right;border-bottom:1px solid #405164}table{border-collapse:collapse}
section{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}img{width:100%}
h2,a,b{color:#ffd991}article{overflow:auto}h2{margin-top:2rem}</style>
<h1>雨森 167 · 連續重播</h1>
<p>預設服裝與裝備。三個動作從頭至尾以 30 Hz 取樣，逐步檢查完整手臂與袖布內外層。這些結果不涵蓋全部動作、轉場、裙擺接觸或即時效能。</p>
<p><b>待修正</b>　跑步彎肘時的布面壓縮、摺疊與運算速度。耗時僅含離線 fitFrame，不含渲染。</p>
<article><table><tr><th>版本</th><th>動作</th><th>穿臂／姿勢</th><th>縱向誤差 mm</th><th>橫向誤差 mm</th><th>面積偏差</th><th>單步中位數 ms</th></tr>"""
    ]
    for version, path in [
        ("165", ROOT / "rain82cloth165" / "arc"),
        (old_id, base / old_key),
        (new_id, room / new_key),
    ]:
        for key, value in load(path, "audit.json").items():
            m = value["peaks"]
            page.append(
                f"""<tr><td>{version}</td><td>{key}</td><td>{value["affected"]} / {value["steps"]}</td><td>{m["length"][0]:.3f}</td><td>{m["width"][0]:.2f}</td><td>{m["areaPct"][0]:.2f}%</td><td>{value["medianFitMs"]:.1f}</td></tr>"""
            )
    page.append(
        '</table></article><p><a href="radii/audit.json">167 量測紀錄</a>　<a href="../rain82cloth166/review.html">166 採礦比較</a></p>'
    )
    old = load(base / "surface", "result.json")
    new = load(room / "surface", "result.json")
    if len(new["results"]) != 10:
        raise ValueError("Capture count")
    for d in (base, room):
        if digest(d / "studio.js") != load(d / "surface", "served.json")["studio.js"]:
            raise ValueError("Player drift")
    for a, b in zip(old["results"], new["results"], strict=True):
        if a["motion"] != b["motion"] or a["body"] != b["body"]:
            raise ValueError("Arm surface changed")
        page.append(f"<h2>{b['motion']}</h2>")
        for name, row in [(old_id, a), (new_id, b)]:
            page.append(f"<b>{name}</b><section>")
            for picture in row["pictures"]:
                if not picture.startswith("data:image/jpeg;base64,"):
                    raise ValueError("Bad image")
                page.append(
                    f'<img loading="lazy" alt="{row["motion"]} · {name}" src="{picture}">'
                )
            page.append("</section>")
    replay(room, True, room / "surface" / "result.json", "surface166.cjs")
    html = "".join(page).replace("radii/audit.json", new_key + "/audit.json")
    html = html.replace("167 ", new_id + " ")
    (room / "review.html").write_text(html + "</html>", encoding="utf8")


if __name__ == "__main__":
    main()
