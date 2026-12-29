"""Present corresponding viewer captures of the mining stroke, isolated and dressed."""

import json
from resume_amemori import ROOT

base = ROOT / "rain82drape154"
room = ROOT / "rain82drape155"


def frames(folder):
    return json.loads((folder / "result.json").read_bytes())["pictures"]


data = [
    [frames(base / "settle"), frames(room / "settle")],
    [frames(base / "cycleSlip"), frames(room / "cycleSlip")],
]
for a, b in data:
    if a.keys() != b.keys():
        raise ValueError("Mismatch")
html = """<!doctype html><html lang="zh-Hant"><meta charset=utf-8><meta name="viewport" content="width=device-width"><title>雨森 · 採礦袖口</title>
<style>
body{max-width:960px;margin:24px auto;padding:0 16px;font:16px/1.55 system-ui;background:#19191e;color:#eee}
header,nav{display:flex;align-items:center;gap:10px;flex-wrap:wrap}header{justify-content:space-between}a{color:#ffc58d}
h1{font-size:22px}nav{margin:12px 0}button,select{padding:7px 12px;background:#322e38;color:inherit;border:1px solid #766476;border-radius:6px;font:inherit;cursor:pointer}
section{display:grid;grid-template-columns:1fr 1fr;gap:10px}figure{margin:0}img{display:block;width:100%}input{width:100%;accent-color:#f6ba86}small{color:#ddcbbe}figcaption{margin-bottom:6px}
</style><header><h1>雨森 · 採礦袖口</h1><a href="http://127.0.0.1:18956/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=mine_pick">開啟 155 展示間 ↗</a></header>
<nav><select id="mode"><option>第 18 幀停住</option><option>完整揮擊與收勢</option></select>
<select id="angle"><option>著裝</option><option>右袖</option><option>左袖</option><option>右袖側面 A</option><option>左袖側面 A</option><option>右袖側面 B</option><option>左袖側面 B</option><option>右前方</option><option>左前方</option><option>背面</option><option>遠景</option><option selected>固定正面</option><option>固定側面 A</option><option>固定側面 B</option><option>固定背面</option></select>
<button id="prev">上一張</button><button id="next">下一張</button><span id="label"></span></nav>
<section><figure><figcaption>154 · 原版</figcaption><img id="a"></figure><figure><figcaption>155 · 袖尖垂落</figcaption><img id="b"></figure></section>
<input type="range" min="0" id="seek"><small>同姿勢截圖。獨立袖口的鏡頭跟隨開口方向。停住測試固定手臂，布料繼續模擬。</small>
<div id="views"><h2>155 · 著裝視角</h2><section>
<figure><figcaption>右前方</figcaption><img id="v10"></figure>
<figure><figcaption>左前方</figcaption><img id="v7"></figure>
<figure><figcaption>背面</figcaption><img id="v8"></figure>
<figure><figcaption>遠景</figcaption><img id="v9"></figure></section><h2>固定鏡頭</h2><section>
<figure><figcaption>正面</figcaption><img id="v11"></figure>
<figure><figcaption>背面</figcaption><img id="v14"></figure>
<figure><figcaption>側面 A</figcaption><img id="v12"></figure>
<figure><figcaption>側面 B</figcaption><img id="v13"></figure></section></div>
<script>
const pairs=DATA,el=id=>document.getElementById(id),mode=el('mode'),angle=el('angle'),seek=el('seek');
function show(end=false){
 for(let i=3;i<angle.options.length;i++)angle.options[i].disabled=mode.selectedIndex===1;
 if(mode.selectedIndex===1&&angle.selectedIndex>2)angle.selectedIndex=2;
 const pair=pairs[mode.selectedIndex],keys=Object.keys(pair[0]);
 seek.max=keys.length-1;
 if(end)seek.value=seek.max;
 const j=keys[seek.value];
 el('views').hidden=mode.selectedIndex!==0;
 if(!mode.selectedIndex)for(let i=7;i<=14;i++)el('v'+i).src=pair[1][j][i];
 for(const [i,k] of ['a','b'].entries())el(k).src=pair[i][j][[0,1,2,3,4,5,6,10,7,8,9,11,12,13,14][angle.selectedIndex]];
 el('label').textContent=mode.selectedIndex===0&&j>18?'停住 '+((j-18)/30).toFixed(2)+' 秒':'第 '+j+' 幀';
}
seek.oninput=()=>show();mode.onchange=()=>show(true);angle.onchange=()=>show();
el('prev').onclick=()=>{seek.stepDown();show()};el('next').onclick=()=>{seek.stepUp();show()};show(true);
</script></html>"""
(room / "review.html").write_text(
    html.replace("DATA", json.dumps(data)), encoding="utf8"
)
