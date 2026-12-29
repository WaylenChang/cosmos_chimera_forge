"""Create a paired local gallery and verify the identity of archived inputs."""

import json
import sys
import numpy as np
from cloth162 import digest, ROOT
from resume_drape155 import tip_offset


def load(path):
    hashes = json.loads((path / "served.json").read_bytes())
    if hashes["studio.js"] != digest(
        (path if (path / "studio.js").exists() else path.parent) / "studio.js"
    ) or hashes["amemori_sumiha-astra_fit.glb"] != digest(
        ROOT / "rain82drape155" / "amemori_sumiha.glb"
    ):
        raise ValueError(path)
    return json.loads((path / "result.json").read_bytes())


def main(version="162"):
    room = ROOT / ("rain82cloth" + version)
    trials = [
        ("155", load(ROOT / "rain82drape155" / "settle")),
        ("156", load(ROOT / "rain82cloth156" / "layer")),
        ("160c", load(ROOT / "rain82cloth160" / "holdc")),
        ("161", load(ROOT / "rain82cloth161" / "hold")),
        *(
            (
                str(i),
                load(ROOT / f"rain82cloth{i}" / ("carryHold" if i == 164 else "hold")),
            )
            for i in range(162, int(version))
        ),
        (version, load(room / sys.argv[2])),
    ]
    poses = load(room / sys.argv[1])
    for trial in sys.argv[1:3]:
        if digest(room / trial / "studio.js") != digest(room / "studio.js"):
            raise ValueError("Different releases")
    reference = np.array([r["bones"] for r in trials[0][1]["results"]])

    def length(a):
        return np.linalg.norm(np.diff(a, axis=-2), axis=-1).sum(-1) * 1000

    html = [
        """<!doctype html><meta charset="utf-8"><title>雨森 VERSION · 布料檢查</title>
<style>body{max-width:1180px;margin:2em auto;background:#14202b;color:#edf4fc;font:16px/1.6 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:5px}figure{flex:1;margin:0}img{width:100%}h2{border-top:1px solid #496276;padding-top:1em}b,a{color:#ffd48c}</style>
<h1>雨森 VERSION · 布料檢查</h1><p>實驗版，尚未驗收。<a href="#poses">動作抽測</a></p>
<h2>採礦停手</h2><p>第 18 步停手，再保持相同手臂姿勢 42 步。回擺以最後一步為參照。袖尖偏移取上方 120 mm 處的水平距離。</p>"""
    ]

    if int(version) >= 164:
        study = room / {"164": "continuous", "165": "arc", "166": "axial"}[version]
        if json.loads((study / "served.json").read_bytes())["studio.js"] != digest(
            room / "studio.js"
        ):
            raise ValueError("Survey drift")
        audit = json.loads((study / "audit.json").read_bytes())
        table = [
            '<h2>逐步重播</h2><p>每秒取 30 個姿勢，從頭到尾逐步量測。相交欄列出袖子穿臂的姿勢數。運算時間僅含離線 fitFrame，不含繪圖。</p><table cellpadding="8"><tr><th>動作</th><th>相交／姿勢</th><th>最大縱向誤差</th><th>最大橫向誤差</th><th>最大面積偏差</th><th>每步耗時中位數</th></tr>'
        ]
        for key, value in audit.items():
            peak = value["peaks"]
            table.append(
                f"<tr><td>{key}</td><td>{value['affected']} / {value['steps']}</td><td>{peak['length'][0]:.3f} mm</td><td>{peak['width'][0]:.2f} mm</td><td>{peak['areaPct'][0]:.2f}%</td><td>{value['medianFitMs']:.1f} ms</td></tr>"
            )
        table.append(f'</table><a href="{study.name}/audit.json">開啟逐步檢查摘要</a>')
        html[0] = html[0].replace("<h2>採礦停手", "".join(table) + "<h2>採礦停手")

    def shot(image, label):
        if not image.startswith("data:image/jpeg;base64,"):
            raise ValueError("Invalid capture")
        return f'<figure><img loading="lazy" src="{image}"><figcaption>{label}</figcaption></figure>'

    for name, data in trials:
        rows = data["results"]
        if len(rows) != 61:
            raise ValueError(name)
        np.testing.assert_array_equal(reference, np.array([r["bones"] for r in rows]))
        pts = np.array([r["points"] for r in rows])
        err = abs(length(pts) - length(data["bind"])).max()
        travel = np.linalg.norm(pts[18:, :, -1] - pts[-1, :, -1], axis=-1).max() * 1000
        grids = np.array([r["grid"] for r in rows if r["grid"] is not None]).reshape(
            -1, 4, 41, 57, 3
        )
        lean = np.linalg.norm(tip_offset(grids[-1], 0.12), axis=-1) * 1000
        hits = sum(len(h) for r in rows for h in r["hits"])
        html.append(
            f"<p><b>{name}</b>　袖口長度最大誤差 {err:.2f} mm　回擺 {travel:.1f} mm　右／左袖尖偏移 {lean[0]:.1f}／{lean[1]:.1f} mm　手臂相交取樣 {hits}</p>"
        )
        thickness = np.array([r["gap"] for r in rows])
        original = np.array([r["gap"] for r in trials[0][1]["results"]])
        delta = np.max(np.abs(thickness - original)) * 1000
        end = np.linalg.norm(pts[-2, :, -1] - pts[-1, :, -1], axis=-1).max() * 1000
        html.append(
            f"<p>與 155 內外層間距最大差 {delta:.3f} mm　最後一步位移 {end:.3f} mm</p>"
        )
        print(name, err, travel, lean, hits, delta, end)
    for step in (0, 15, 18, 20, 24, 34, 45, 60):
        html.append(f"<h3>第 {step} 步</h3>")
        for view in (0, 11, 12, 13, 14):
            html.append(
                "<section>"
                + "".join(
                    shot(data["pictures"][str(step)][view], name)
                    for name, data in trials
                )
                + "</section>"
            )
    html.append(
        '<h2 id="poses">VERSION · 動作抽測</h2><p>從動作中點開始計算四個姿勢，只檢查最後一個姿勢。縱向逐欄量測。相交數是袖子與手臂的三角形取樣，包含內襯。同一處可能命中多個三角形。</p>'
    )
    for r in poses["results"]:
        motion = r["motion"]
        if int(version) >= 164:
            belts = [v for k, v in r["bottoms"].items() if k.startswith("Waist_sling")]
            if len(belts) != 2:
                raise ValueError("Missing waist sling")
            html.append(
                f"<p>{motion} 腰帶長度最大誤差 {max(v[0] for v in belts):.4f} mm　截面直徑最大誤差 {max(v[1] for v in belts):.4f} mm</p>"
            )
        hits = sum(map(len, r["hits"]))
        html.append(
            f"<h3>{motion}　縱向最大誤差 {max(s[1] for s in r['stats']):.3f} mm　橫向最大誤差 {max(max(abs(x[0]), abs(x[1])) for x in r['strain']):.1f} mm　面積偏差 {max(abs(x[2]) for x in r['strain']):.2f}%　相交取樣 {hits}</h3>"
        )
        html.append(
            "<section>"
            + "".join(shot(image, "") for image in poses["pictures"][motion])
            + "</section>"
        )
    (room / "review.html").write_text(
        "".join(html).replace("VERSION ·", version + " ·"), encoding="utf8"
    )


if __name__ == "__main__":
    main(sys.argv[3] if len(sys.argv) > 3 else "162")
