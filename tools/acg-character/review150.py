"""Make an offline synchronized comparison of the two mounted players."""

import json
from resume_amemori import ROOT

room = ROOT / "rain82fall150"
pairs = []
for folder, source in [("control", "rain82hem149"), ("motionD", room.name)]:
    import hashlib

    d = room / folder
    if (
        json.loads((d / "served.json").read_bytes())["studio.js"]
        != hashlib.sha256((ROOT / source / "studio.js").read_bytes()).hexdigest()
    ):
        raise ValueError(folder)
    pairs.append(json.loads((d / "result.json").read_bytes()))
if (
    pairs[0]["summary"] != pairs[1]["summary"]
    or pairs[0]["pictures"].keys() != pairs[1]["pictures"].keys()
):
    raise ValueError("Unmatched samples")
html = """<!doctype html><html lang="zh-Hant"><meta charset=utf-8><meta name="viewport" content="width=device-width"><title>雨森 · 布料動態</title>
<style>
body{max-width:960px;margin:24px auto;padding:0 16px;font:16px/1.55 system-ui;background:#19191e;color:#eee}
header,nav{display:flex;align-items:center;gap:10px;flex-wrap:wrap}header{justify-content:space-between}a{color:#ffc58d}
h1{font-size:22px}nav{margin:12px 0}button,select{padding:7px 12px;background:#322e38;color:inherit;border:1px solid #766476;border-radius:6px;font:inherit;cursor:pointer}
section{display:grid;grid-template-columns:1fr 1fr;gap:10px}figure{margin:0}img{display:block;width:100%}input{width:100%;accent-color:#f6ba86}small{color:#ddcbbe}figcaption{margin-bottom:6px}
</style>
<header><h1>雨森 · 裙擺與袖口</h1><a href="http://127.0.0.1:18951/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit">開啟 150 展示間 ↗</a></header>
<nav><select id="clip"><option value="chr_run">跑步</option><option value="chr_walk">走路</option></select>
<select id="angle"><option value="1">側面</option><option value="0">正面</option><option value="2">袖口近照</option><option value="3">袖身近照</option></select>
<button id="toggle">暫停</button><button id="prev">上一幀</button><button id="next">下一幀</button>
<select id="rate"><option value=".5">半速</option><option value="1">原速</option><option value=".25">四分之一速</option></select><span id="index"></span></nav>
<section><figure><figcaption>149 · 原版</figcaption><img id="a"></figure><figure><figcaption>150 · 調整後</figcaption><img id="b"></figure></section>
<input type="range" min="0" value="0" id="seek"><small>展示間逐幀截圖。拖動滑桿檢查換腿，最後兩張為固定姿勢後的回落取樣。袖子近照固定在第 4 幀。</small>
<script>
const data=DATA,el=id=>document.getElementById(id),clip=el('clip'),angle=el('angle'),seek=el('seek');
let frame=0,last=0,playing=true;
function show(){
 const name=clip.value,n=data[0].summary[name],still=+angle.value>1;
 frame=(frame+n+2)%(n+2);
 const j=still?4:frame<n?frame:frame===n?n+3:n+11;
 for(const [i,key] of ['a','b'].entries())el(key).src=data[i].pictures[name+j][+angle.value];
 seek.max=n+1;seek.value=still?4:frame;
 for(const k of ['toggle','prev','next','rate','seek'])el(k).disabled=still;
 el('index').textContent=j>=n?'回落 '+(j-n+1):'第 '+j+' 幀';
 el('toggle').textContent=playing?'暫停':'播放';
}
function step(d){playing=false;frame+=d;show()}
el('prev').onclick=()=>step(-1);el('next').onclick=()=>step(1);
el('toggle').onclick=()=>{playing=!playing;last=0;show()};
seek.oninput=()=>{frame=+seek.value;step(0)};
clip.onchange=()=>{frame=0;show()};angle.onchange=show;
function tick(t){
 if(playing&&+angle.value<2){
  if(!last)last=t;
  const duration=1000/(30*Number(el('rate').value)),count=Math.floor((t-last)/duration);
  if(count){frame+=count;last+=duration*count;show()}
 }
 requestAnimationFrame(tick)
}
show();requestAnimationFrame(tick);
</script></html>"""
(room / "review.html").write_text(
    html.replace(
        "DATA", json.dumps([{k: a[k] for k in ("summary", "pictures")} for a in pairs])
    ),
    encoding="utf8",
)
