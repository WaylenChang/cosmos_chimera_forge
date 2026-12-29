"""Compare paired captures made with the arm probe, including hidden skin."""

import json
import sys
import collections
import numpy as np
from resume_silk133 import ROOT, read, compare, CLIPS

version = int(sys.argv[1]) if len(sys.argv) > 1 else 134
room = ROOT / f"rain82silk{version}"
control = ROOT / "rain82silk134" / "control"
baseline = 133
if version >= 142:
    baseline = 141
    control = ROOT / "rain82silk141" / "live"
if (room / "motion.js").read_bytes() != (control.parent / "motion.js").read_bytes():
    raise ValueError("Probe mismatch")
folders = [control, room / "live"]
runs = [read(control, ROOT / f"rain82silk{baseline}"), read(room / "live", room)]
metrics = compare(*runs)
for name, n in CLIPS.items():
    print(name)
    for m in metrics[name]:
        print(
            {
                k: round(m[k], 2)
                for k in [
                    "up",
                    "drop_mm",
                    "arc_mm",
                    "lower_mm",
                    "relative_step_mm",
                    "worst_mm",
                ]
            }
        )
    for side in ["Left", "Right"]:
        data = []
        for run in runs:
            rows = [
                (r["j"], f, h)
                for r in run
                if r["name"] == name and not r["hold"]
                for f, p in enumerate(r["values"])
                if p["side"] == side
                for h in p["hits"]
            ]
            data.append(collections.Counter((j, f) for j, f, h in rows))
        a, b = data
        print(
            side,
            sum(a.values()),
            sum(b.values()),
            "new",
            sorted(b.keys() - a.keys()),
            "worse",
            len(b - a),
            "remaining",
            sorted(set(j for j, f in b)),
            collections.Counter(h[0] for j, f, h in rows),
            collections.Counter(
                (h[1] // 5, h[2] // 10) for j, f, h in rows
            ).most_common(8),
        )
    grids = [
        np.array(
            [
                [p["points"] for p in r["values"]]
                for r in run
                if r["name"] == name and not r["hold"]
            ]
        ).reshape(n, 4, 9, 15, 3)
        for run in runs
    ]
    if name == "chr_walk" and version >= 142 and not np.array_equal(*grids):
        raise ValueError("Walk regression")
    previous = None
    for grid_id, x in enumerate(grids):
        y = 1000 * x[..., 1]
        up = y[:, :, 8] - y[:, :, 6]
        m = metrics[name][grid_id]
        m["full_up"] = int((up > 0).sum())
        m["full_peak_mm"] = max(0.0, float(up.max()))
        root = x[:, :, :4, 0]
        m["root_max_step_mm"] = float(
            1000 * np.linalg.norm(np.roll(root, -1, axis=0) - root, axis=-1).max()
        )
        if previous is not None:
            m["new_upturns_step_face_column"] = [
                [int(j), int(f), int(c * 4)]
                for j, f, c in np.argwhere((up > 0) & (previous <= 0))
            ]
            print(
                "new upturn samples",
                len(m["new_upturns_step_face_column"]),
                "root max step mm",
                round(m["root_max_step_mm"], 1),
            )
        previous = up
        reverse = np.maximum(0, np.diff(y[:, :, 5:], axis=2))
        print(
            "all columns up",
            (up > 0).sum(),
            "per face",
            (up > 0).sum(axis=(0, 2)),
            "peak",
            round(up.max(), 2),
            "lower upward travel mean",
            round(reverse.sum(axis=2).mean(), 2),
        )
        left, right = x[:, :, :-1, :-1], x[:, :, :-1, 1:]
        bottom, tip = x[:, :, 1:, :-1], x[:, :, 1:, 1:]

        def area(a, b, c):
            return np.linalg.norm(np.cross(b - a, c - a), axis=-1) * 5000

        grid_area = area(left, right, bottom) + area(bottom, right, tip)
        print(
            "coarse area cm2",
            [
                round(g.sum((2, 3)).mean(), 1)
                for g in (grid_area[:, :, :2], grid_area[:, :, 2:])
            ],
        )
        print(
            "max seam mm",
            1000
            * np.linalg.norm(x[:, ::2, [0, 8]] - x[:, 1::2, [0, 8]], axis=-1).max(),
        )
    print(
        "root shift mm",
        np.percentile(
            1000 * np.linalg.norm((grids[1] - grids[0])[:, :, :, 0], axis=-1),
            [50, 99, 100],
        ),
    )
(room / "metrics.json").write_text(json.dumps(metrics, indent=2))
runs = [json.loads((folder / "result.json").read_bytes()) for folder in folders]
counts = [
    {
        r["name"] + str(r["j"]): [
            sum(len(p["hits"]) for p in r["values"] if p["side"] == side)
            for side in ["Left", "Right"]
        ]
        for r in run["results"]
        if not r["hold"]
    }
    for run in runs
]


def lift(frame):
    y = np.array([p["points"] for p in frame["values"]]).reshape(4, 9, 15, 3)[..., 1]
    up = 1000 * (y[:, 8] - y[:, 6])
    return [round(max(0.0, float(z.max())), 1) for z in (up[:, 6:], up[:, :6])]


heights = [
    {r["name"] + str(r["j"]): lift(r) for r in run["results"] if not r["hold"]}
    for run in runs
]
page = """<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森｜袖襬動態</title>
<style>body{background:#10151e;color:#eeedf3;font:16px/1.6 system-ui;max-width:950px;margin:2em auto;padding:0 14px}a,small{color:#81dbcd}button,select{font:inherit;color:inherit;background:#203346;border:1px solid #577488;border-radius:5px;padding:.3em .7em}main{display:flex;gap:8px;margin:14px 0}figure{flex:1;margin:0;text-align:center;background:#24394a}figure:last-child{background:#195952}img{width:100%;display:block}input{width:55%;vertical-align:middle}</style>
<small>AMEMORI　 /　133 → VERSION</small><h2>袖襬垂墜與擺動</h2>
<select id="act"><option value="chr_mine_pick">採礦</option><option value="chr_walk">走路</option><option value="chr_run">跑步</option></select>
<select id="cam"><option>正面</option><option>側面</option></select>
<select id="rate"><option value="1">原速</option><option value=".5">半速</option><option value=".25">四分之一速</option></select>
<a id="link">開啟新版試衣間 ↗</a>
<main><figure>133<img><output id="old"></output></figure><figure>VERSION<img><output id="new"></output></figure></main>
<button id="play">暫停</button> <input id="seek" type="range" min="0" step="2" value="0"><output id="time"></output>
<p>同一姿勢、相同鏡位。各播放一輪後，每兩個模擬步擷取一次畫面。滑桿可逐格比較。只檢查袖面、內襯及滾邊與手臂。數字是該姿勢與手臂交叉的袖布三角形數量。</p><p id="hits"></p>
VERSION_NOTES<script>
const heights=HEIGHTS,counts=COUNTS,pics=IMAGES,clips=CLIPS,$=id=>document.getElementById(id),bar=$('seek');
let moving=true,start=performance.now(),last='';
function reset(){start=performance.now();bar.value=0;last=''}
$('act').onchange=$('rate').onchange=reset;
function play(on){moving=on;$('play').textContent=on?'暫停':'播放';start=performance.now()-1000*bar.value/30/$('rate').value}
$('play').onclick=()=>play(!moving);bar.oninput=()=>play(false);
function frame(t){
 const key=$('act').value,n=clips[key],cam=$('cam').selectedIndex;
 bar.max=2*Math.floor((n-1)/2);
 if(moving)bar.value=2*Math.floor(((Math.max(0,t-start)*.03*$('rate').value)%n)/2);
 const i=key+bar.value;
 if(last!==i+':'+cam){
  document.querySelectorAll('img').forEach((img,k)=>img.src=pics[k][i][cam]);
  $('link').href='http://127.0.0.1:PORT/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait='+key.slice(4);
  heights.forEach((h,k)=>$(k?'new':'old').textContent='反翹最高值　自由袖面 '+h[i][0]+' mm　近衣身 '+h[i][1]+' mm');
  $('hits').textContent=counts.map((run,k)=>(k?'VERSION':'133')+'　左袖 '+run[i][0]+'　右袖 '+run[i][1]).join('　　　');
  $('time').value=bar.value+' / '+n;last=i+':'+cam
 }
 requestAnimationFrame(frame)
}
requestAnimationFrame(frame)
</script></html>"""
(room / "review.html").write_text(
    page.replace("133", str(baseline))
    .replace(
        "VERSION_NOTES",
        "<p>141 版採礦第 5–13 步仍有局部反翹，肩部貼合仍需檢視。零交叉只代表採樣姿勢。</p>"
        if version == 141
        else "",
    )
    .replace("VERSION", str(version))
    .replace("PORT", str(18801 + version))
    .replace("CLIPS", json.dumps(runs[0]["summary"]))
    .replace("HEIGHTS", json.dumps(heights))
    .replace("COUNTS", json.dumps(counts))
    .replace("IMAGES", json.dumps([x["pictures"] for x in runs])),
    encoding="utf8",
)
