"""Append synchronized orthographic sample playback to a fresh review115 report."""

from pathlib import Path
import sys
import json
import numpy as np

room = Path(sys.argv[1])
page = room / "review.html"


def read(f):
    return json.loads(f.read_bytes())


baseline = sys.argv[2] if len(sys.argv) > 2 else "114"
control = room.parent / (
    "rain82silk115/base" if baseline == "114" else f"rain82silk{int(baseline)}/check"
)
runs = [read(p / "result.json")["results"] for p in (control, room / "check")]
soft = read(room / "softness.json")
names = ["跑步", "採礦", "救援", "待機", "長待機", "走路", "交談待機", "拾取"]
data = {}
for name, clip in zip(names, dict.fromkeys(f["name"] for f in runs[0]), strict=True):
    paths = []
    for run in runs:
        frames = [f for f in run if f["name"] == clip][:-2]
        pts = np.array([[p["points"] for p in f["values"]] for f in frames]).reshape(
            -1, 4, 9, 15, 3
        )
        paths.append(np.rint(1000 * pts[:, :, 2:, 4:]).astype(int))
    grid = np.stack(paths)
    bounds = grid.reshape(-1, 3)
    data[name] = dict(
        grid=grid.tolist(),
        dt=frames[1]["t"],
        center=((bounds.min(0) + bounds.max(0)) / 2).tolist(),
        span=int(np.ptp(bounds, axis=0).max()),
        rms=[
            [round(soft[clip][k][band]["rms_mm"], 3) for k in ("control", "candidate")]
            for band in ("lower", "distal")
        ],
    )
html = """<h2>袖襬同步回放</h2><p>線條顯示試衣間取樣的袖布外層，兩版共用視角與比例。下方數字是扣除平移和旋轉後，每步的局部變形量。靜態圖與接觸統計見下方。</p>
<select id="motion"></select><select id="viewpoint"><option>正面</option><option>側面</option></select>
<button id="pause">暫停</button> <input id="timebar" type="range" min="0" value="0"><output id="sample"></output>
<canvas id="chart" width="960" height="430" style="width:100%;background:#08111c"></canvas><p id="stats"></p>
<script>
(()=>{
const data=DATA,el=id=>document.getElementById(id),ctx=el('chart').getContext('2d'),bar=el('timebar'),selector=el('motion');
for(const key in data)selector.add(new Option(key,key));
selector.selectedIndex=INITIAL;
let playing=true,start=performance.now();
selector.onchange=()=>{start=performance.now();bar.value=0};
function toggle(on){playing=on;el('pause').textContent=on?'暫停':'播放';start=performance.now()-bar.value*data[selector.value].dt*1000}
el('pause').onclick=()=>toggle(!playing);bar.oninput=()=>toggle(false);
function draw(t){
 const {grid,dt,center,span,rms}=data[selector.value],axis=el('viewpoint').selectedIndex?2:0;
 bar.max=grid[0].length-1;
 if(playing)bar.value=Math.floor(Math.max(0,t-start)/1000/dt)%grid[0].length;
 el('sample').value=(dt*bar.value).toFixed(2)+' 秒';
 el('stats').textContent='袖身 '+rms[0].join(' → ')+' mm　袖口 '+rms[1].join(' → ')+' mm';
 ctx.clearRect(0,0,960,430);
 grid.forEach((run,i)=>{
  ctx.font='18px system-ui';ctx.fillStyle='#e8ecef';ctx.fillText(i?'VERSION':'BASELINE',i*480+20,28);
  run[bar.value].forEach((panel,j)=>{
   ctx.strokeStyle=['#82dacf','#448984','#fabe7d','#b38360'][j];
   for(const line of [...panel,...panel[0].map((_,k)=>panel.map(row=>row[k]))]){
    ctx.beginPath();
    for(const p of line)ctx.lineTo(240+i*480+(p[axis]-center[axis])*380/span,226-(p[1]-center[1])*380/span);
    ctx.stroke()
   }
  })
 });
 requestAnimationFrame(draw)
}
requestAnimationFrame(draw)
})();
</script>"""
text = page.read_text(encoding="utf8")
if baseline == "114":
    text = text.replace("clip.value='chr_mine_pick17'", "clip.value='chr_idle_long60'")
extra = room / "between/summary.html"
if extra.exists():
    html += extra.read_text(encoding="utf8")
marker = '<select id="clip">'
assert text.count(marker) == 1 and 'id="chart"' not in text
page.write_text(
    text.replace(
        marker,
        html.replace("INITIAL", "1" if baseline == "126" else "4")
        .replace("BASELINE", baseline)
        .replace("VERSION", room.name[-3:])
        .replace("DATA", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
        + marker,
    ),
    encoding="utf8",
)
