"""Compare matched holds with the skin-space opening probe and unchanged 155 arm matrices."""
from pathlib import Path
from cloth252 import ROOT,room,digest
import json,sys

def load(version):
    folder=ROOT/f'rain82cloth{version}/hold{version}'
    if version==155:
        player=ROOT/'rain82drape155'
        value=json.loads((ROOT/'rain82cloth242/hold242/hold.json').read_bytes())['155']
    else:
        player=folder.parent
        sample=json.loads((folder/'hold.json').read_bytes())
        value=sample['result']
    tape_path=folder/'tape.json'
    if not tape_path.is_file():
        tape_path=room/f'openings{version}.json'
    tape=json.loads(tape_path.read_bytes())
    assert tape['served']['studio.js']==digest(player/'studio.js')
    assert tape['served']['amemori_sumiha-astra_fit.glb']==digest(ROOT/'rain82drape155/amemori_sumiha.glb')
    if version!=155:
        assert tape['served']==sample['served']
    assert len(value['steps'])==61 and value['armDrift']<=1e-5
    hidden=[]
    for side in ('right','left'):
        assert len(tape[side])==2
        for panel in tape[side]:
            assert [s['j'] for s in panel]==list(range(0,201,2))
            assert all(len(s['eyes'])==4 for s in panel)
            hidden.append(sum(all(k[0]!='visible' for k in s['eyes']) for s in panel))
    return value,hidden

if __name__=='__main__':
    for version in map(int,sys.argv[1:]):
        r,hidden=load(version)
        print(version,hidden,*[tuple(round(a,2) for a in r['steps'][-1][k]) for k in ('angle','turn')],
              *[round(r[k],5) for k in ('minGap','maxGap','maxLengthError','seam','endMotion')],r['hitSteps'])
def report(versions):
    assert len(set(versions))==len(versions)
    dest=ROOT/f'rain82cloth{versions[-1]}/hold{versions[-1]}'
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="UTF-8"><title>雨森 | 採礦袖口比較</title>
<style>body{margin:2em auto;max-width:1340px;padding:0 1em;background:#101824;color:#eff5ff;font:16px/1.6 system-ui}a{color:#97deff}table{width:100%}th,td{padding:8px;border-bottom:1px solid #415575;text-align:right}div{display:grid;gap:4px}img{width:100%}b{position:sticky;top:0;text-align:center;background:#293e56}summary{cursor:pointer;padding:1em 0;font-weight:bold}h3{grid-column:1/-1;margin:8px 0 0}</style>
<h1>雨森 · 採礦碰擊與停頓</h1><p>第 18 步起固定手臂，布料繼續受力至第 60 步。左右各兩片布，各取 101 站。下表統計末步在各自袖口近拍中，四個取樣點都被擋住的站數。鏡頭隨袖口定位，遮擋不代表穿布。</p>
<table><tr><th>版本</th><th>右袖遮擋</th><th>左袖遮擋</th><th>末步最大局部彎角</th><th>最大縱向誤差 mm</th><th>厚度範圍 mm</th><th>穿臂步數</th></tr>''']
    for v in versions:
        r,(a,b,c,d)=load(v)
        page.append(f'<tr><td>{v}</td><td>{a} / {b}</td><td>{c} / {d}</td><td>{max(r["steps"][-1]["turn"]):.1f}°</td><td>{r["maxLengthError"]:.3f}</td><td>{r["minGap"]:.3f} – {r["maxGap"]:.3f}</td><td>{len(r["hitSteps"])}</td></tr>')
    page.append('</table>')
    if versions[-1]==258:
        page.append('<p>258 右袖下段遮擋減少，右側仍有急彎，左側上方近拍可見空隙。<a href="../validation258/status.html">六動作檢查</a></p>')
    for j in (18,24,60,15,20,28,34,45,0,8):
        page.append(f'<details {"open" if j==60 else ""}><summary>第 {j} 步</summary><div style="grid-template-columns:repeat({len(versions)},1fr)">')
        page.extend(f'<b>{v}</b>' for v in versions)
        for k,name in enumerate(('穿著服裝','右袖','左袖','右袖側面','左袖側面','右袖另一側','左袖另一側','側面','低視角','仰視','反側','正面','側面','另一側','背面')):
            page.append(f'<h3>{name}</h3>')
            for v in versions:
                src=242 if v==155 else v
                file=f'../../rain82cloth{src}/hold{src}/{v}_{j}_{k}.jpg'
                assert (dest/file).is_file()
                page.append(f'<img loading="lazy" src="{file}" alt="{v} 第 {j} 步 {name}">')
        page.append('</div></details>')
    (dest/'review.html').write_text(''.join(page)+'</html>',encoding='utf8')

if __name__=='__main__' and len(sys.argv)>2:
    report(list(map(int,sys.argv[1:])))
