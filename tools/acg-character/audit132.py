"""Check local gravity, dynamic shape and release after the actor stops."""

import json
import sys
import numpy as np
from resume_silk114 import residual, receipts
from resume_amemori import ROOT

version = int(sys.argv[1])
room = ROOT / f"rain82silk{version}"
runs = []
for name, player in [("control", room.parent / "rain82silk131"), ("live", room)]:
    path = (ROOT / "rain82silk132" if name == "control" else room) / name
    receipts(path, player)
    runs.append(json.loads((path / "result.json").read_bytes()))
for a, b in zip(*[r["results"] for r in runs], strict=True):
    assert all(a[k] == b[k] for k in ["name", "j", "t", "hold", "bones"])
    assert [p["n"] for p in a["values"]] == [p["n"] for p in b["values"]]
assert runs[0]["summary"] == runs[1]["summary"]
stats = {}


def rms(x):
    return float(np.mean(x * x) ** 0.5)


for name, n in runs[0]["summary"].items():
    stats[name] = []
    for run in runs:
        frames = [f for f in run["results"] if f["name"] == name]
        p = np.array(
            [[v["points"] for v in f["values"]] for f in frames], dtype=float
        ).reshape(n + 31, 4, 9, 15, 3)
        assert np.isfinite(p).all()
        assert max(np.linalg.norm(p[:, ::2, -1] - p[:, 1::2, -1], axis=-1).flat) < 1e-5
        lower = p[: n + 1, :, 2:, 6:]
        tip = lower[:, :, -1]
        root = lower[:, :, 0]
        edge = 1000 * (lower[:n, :, -3, :, 1] - tip[:n, :, :, 1])
        drop = 1000 * (root[:n, :, :, 1] - tip[:n, :, :, 1])
        hold = p[n:, :, -1, 6:]
        after = np.linalg.norm(np.diff(hold, axis=0), axis=-1) * 1000
        # Estimate signed delay from the dominant horizontal motion of each wrist.
        lags = []
        for f in [0, 2]:
            wrist = root[:-1, f, -2, ::2]
            wrist = wrist - wrist.mean(0)
            axis = np.linalg.svd(wrist, full_matrices=False)[2][0]
            x = wrist @ axis
            y = tip[:-1, f, -2, ::2] @ axis
            scores = [np.dot(x, np.roll(y, -i)) for i in range(-n // 4, n // 4 + 1)]
            lags.append(int(np.argmax(scores)) - ((n + 3) // 4))
        data = dict(
            lip_up=int((edge < 0).sum()),
            samples=edge.size,
            lip_min_mm=float(edge.min()),
            drop_mm=float(drop.mean()),
            min_drop_mm=float(drop.min()),
            lag_steps=lags,
            local_mm=rms(residual(lower)),
            lip_mm=rms(residual(lower[:, :, :, -4:])),
            hold_start_mm=rms(after[:5]),
            hold_end_mm=rms(after[-5:]),
            max_stretch_mm=float(
                np.linalg.norm(np.diff(lower, axis=2), axis=-1).max() * 1000
            ),
        )
        stats[name].append(data)
        print(
            name, *[round(v, 2) if isinstance(v, float) else v for v in data.values()]
        )
(room / "motion.json").write_text(json.dumps(stats, indent=2, allow_nan=False))
page = """<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森｜袖襬動態</title>
<style>body{background:#10151e;color:#eeedf3;font:16px/1.6 system-ui;max-width:950px;margin:2em auto;padding:0 14px}a,small{color:#81dbcd}button,select{font:inherit;color:inherit;background:#203346;border:1px solid #577488;border-radius:5px;padding:.3em .7em}main{display:flex;gap:8px;margin:14px 0}figure{flex:1;margin:0;text-align:center;background:#24394a}figure:last-child{background:#195952}img{width:100%;display:block}input{width:55%;vertical-align:middle}</style>
<small>AMEMORI　 /　131 → VERSION</small><h2>袖襬垂墜與擺動</h2>
<select id="act"><option value="chr_mine_pick">採礦</option><option value="chr_walk">走路</option><option value="chr_run">跑步</option></select>
<select id="cam"><option>正面</option><option>側面</option></select>
<select id="rate"><option value="1">原速</option><option value=".5">半速</option><option value=".25">四分之一速</option></select>
<a id="link">開啟新版試衣間 ↗</a>
<main><figure>131<img></figure><figure>VERSION<img></figure></main>
<button id="play">暫停</button> <input id="seek" type="range" min="0" step="2" value="0"><output id="time"></output>
<p>同一姿勢、相同鏡位。各播放一輪後，每兩個模擬步擷取一次畫面。滑桿可逐格比較。穿插不在本輪檢查範圍。</p>
<script>
const pics=IMAGES,clips=CLIPS,$=id=>document.getElementById(id),bar=$('seek');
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
  $('time').value=bar.value+' / '+n;last=i+':'+cam
 }
 requestAnimationFrame(frame)
}
requestAnimationFrame(frame)
</script></html>"""
(room / "review.html").write_text(
    page.replace("VERSION", str(version))
    .replace("PORT", str(18801 + version))
    .replace("CLIPS", json.dumps(runs[0]["summary"]))
    .replace("IMAGES", json.dumps([x["pictures"] for x in runs])),
    encoding="utf8",
)
