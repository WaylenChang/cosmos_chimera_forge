"""Render the local action index from the audited rows. No player storage access."""
import ast,csv,html
from pathlib import Path
from sources import G
def read_rows(name):
    with (G/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def link(url,label):
    return '<a href="'+html.escape(url,quote=True)+'" target="_blank" rel="noopener">'+label+'</a>'
def build():
    inventory=read_rows('sources.csv')
    audit={(r['weapon'],r['route']):r for r in read_rows('comparison.csv') if r['kind']=='public'}
    assert len(inventory)==len(audit)==155
    kinds=['partial estimate','reference only','composite, see children','missing']
    names=['局部估算','純參考','分段合成','缺影片']
    weapons={'spear_2h':'長槍','banner_2h':'軍旗','staff_2h':'法杖','scythe':'鐮刀'}
    rows=[]
    for r in sorted(inventory,key=lambda r:(list(weapons).index(r['weapon']),not bool(r['eventTick']),r['route'])):
        w,k=r['weapon'],r['route']
        z=audit[w,k];i=kinds.index(r['filmRole']);title=html.escape(r['label'])
        stamp='–'.join(f'{n:.3f}' for n in ast.literal_eval(r['sourceSeconds']))+' s' if r['sourceSeconds'] else ''
        film=html.escape(r['film'])
        video=link(r['compare'],'影片') if r['compare'] else '<span title="沒有可對照片段">影片</span>'
        chain=link(r['queue'],'連招') if r['queue'] else '<span title="非攻擊動作">連招</span>'
        rig=link(r['rig'],'骨架')
        def metric(f,g,delta):
            a,b=float(z[f]),float(z[g])
            attr='more' if b>a+delta else 'less' if b<a-delta else ''
            return f'<td class="metric">{a:.1f} → <strong class="{attr}">{b:.1f}</strong></td>'
        def fmt(v):return html.escape(v).replace(' | ','<br>')
        donors=fmt(r['directInputs'] or r['phaseInputs'])
        rows.append(f'''<tr data-w="{w}" data-i="{i}"><td>{weapons[w]}</td>
<td><details><summary>{title}</summary><aside>{html.escape(r['id'])}<br>{donors}</aside></details><small>{html.escape(k)}</small></td>
<td><b class="c{i}">{names[i]}</b><small>{film} {stamp}</small></td>
{metric("FtravelMm","travelMm",1)}{metric("Fstep","step",1)}
<td class="metric">{float(z['halfGripMm']):.2f}</td><td class="nav">{video}{rig}{chain}</td></tr>''')
    def options(items):
        return '<option value="">全部</option>'+''.join(f'<option value="{k}">{v}</option>' for k,v in items)
    out="""<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>長兵器動作索引 · F / G</title><style>
*{box-sizing:border-box}body{margin:0 auto;padding:24px clamp(12px,3vw,48px);max-width:1540px;background:#101923;color:#e0eaf3;font:15px/1.5 system-ui,"Microsoft JhengHei",sans-serif;font-variant-numeric:tabular-nums}h1{font-size:24px;letter-spacing:.03em;margin:0}header,form{display:flex;align-items:center;flex-wrap:wrap;gap:12px 22px}header{justify-content:space-between}p,label{color:#b6c7d8}p{margin:10px 0 18px}input,select{background:#1a2a37;color:#eff7fa;border:1px solid #466076;border-radius:5px;padding:6px 8px;font:inherit}label{display:flex;align-items:center;gap:7px}input{width:215px}output{color:#6fe0ce;font-weight:600}.pane{border:1px solid #34495e;border-radius:8px;margin:16px 0;overflow:auto;max-height:calc(100vh - 225px);min-height:240px}table{width:100%;min-width:985px;border-spacing:0;text-align:left}th{position:sticky;top:0;color:#c2d4e2;background:#213448;z-index:2;white-space:nowrap}th,td{padding:10px 12px;border-bottom:1px solid #293d4f}td{vertical-align:top}tr:hover{background:#182838}td:nth-child(2){width:26%}td:nth-child(3){width:19%}small,aside{display:block;color:#9cb2c6;font-size:13px}aside{overflow-wrap:anywhere;padding:6px 0}summary{cursor:pointer}summary::marker{color:#77a4bf}.metric{text-align:right;white-space:nowrap}.nav{white-space:nowrap}.nav a,.nav span{display:inline-block;padding:0 6px}.nav span{color:#7c91a6}a,.less,.c0{color:#6fe0ce}a{text-underline-offset:4px}a:hover,a:focus{color:white}.more,.c1{color:#ffc06c}.c2{color:#b9b3ff}.c3{color:#a5b8c7}footer{color:#b6c7d8;font-size:13px}b,strong{font-weight:550}@media(max-width:760px){.pane{max-height:64vh}form{gap:8px}}
</style><header><h1>長兵器動作索引　F / G</h1><a href="http://127.0.0.1:19831/?weapon=staff_2h&amp;opponent=scythe&amp;version=PG" target="_blank" rel="noopener">法杖與鐮刀對戰 ↗</a></header>
<p>展開招式看骨架來源與秒數。影片欄標出實際估算的區間，純參考不驅動姿勢。分段合成請查起手、循環與收尾。</p>
<form onsubmit="return false"><label>武器<select id="weapon">"""+options(weapons.items())+"""</select></label>
<label>影片<select id="film">"""+options(enumerate(names))+"""</select></label>
<label>搜尋<input type="search" id="term" placeholder="招式、動作 ID、來源"></label><output id="count"></output></form>
<div class="pane"><table><thead><tr><th>武器</th><th>招式與來源</th><th>影片依據</th><th class="metric">腳滑 mm　F → G</th><th class="metric">腕轉 °　F → G</th><th class="metric">G 握偏 mm</th><th>比較室 ↗</th></tr></thead><tbody>"""+''.join(rows)+"""</tbody></table></div>
<footer>腳滑取各版本自身著地期間、累計滑移較多的一腳。腕轉取 120 Hz 下最大單幀相對轉角。握偏取持握期間最大半幀偏差。橘色數字表示比 F 增加超過 1 mm 或 1°。連招預設接衝刺。</footer>
<script>
const get=id=>document.getElementById(id),rows=Array.from(document.querySelectorAll('tbody tr'));
function update(){
 let n=0;
 for(const r of rows){
  r.hidden=!!((get('weapon').value&&r.dataset.w!==get('weapon').value)||(get('film').value&&r.dataset.i!==get('film').value)||!r.textContent.toLowerCase().includes(get('term').value.trim().toLowerCase()));
  if(!r.hidden)n++;
 }
 get('count').textContent=n+' / '+rows.length+' 招';
 document.querySelector('.pane').scrollTop=0;
}
document.querySelector('form').addEventListener('input',update);update();
</script></html>"""
    (G/'index.html').write_text(out,encoding='utf-8')
if __name__=='__main__':build()

