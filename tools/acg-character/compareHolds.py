"""Compare mounted hold poses, including absolute tip position relative to the 155 mount."""
from cloth217 import room
import json



def gallery():
    source=json.loads((room/'hold217/hold.json').read_bytes())
    trials={k:source[k] for k in ('155','217')}
    for name in ('218','220','221','222','223','227'):
        path=room/f'probe{name}/hold.json'
        if path.is_file():
            trials[name]=json.loads(path.read_bytes())['result']
    html=['''<!doctype html><meta charset=utf-8><title>雨森 · 採礦袖布</title>
<style>body{margin:2em auto;background:#16212d;color:#e5edf6;max-width:1320px;font:16px/1.6 system-ui}
table{width:100%;text-align:right;font-variant-numeric:tabular-nums;border-collapse:collapse}td,th{padding:7px;border-bottom:1px solid #456}img{width:100%;background:#10151a}section{display:grid;gap:8px;overflow:auto;grid-template-columns:repeat(3,minmax(210px,1fr))}body:has(#all:checked) section{grid-template-columns:repeat(8,minmax(200px,1fr))}body:not(:has(#all:checked)) .trial{display:none}h2{scroll-margin-top:80px}figure{margin:0}nav{position:sticky;top:0;background:#16212d;padding:12px}a{color:#8be1fa;margin-right:20px}</style>
<h1>雨森 · 採礦袖布對照</h1>
<p>同一組手臂動作與布料裁片，61 步。角度由垂直向下起算。袖尖高度差取最後一步的世界座標與 155 相減，正數表示較高。局部上翹取敲擊後每片袖邊向上折返的總高度峰值。長度為沿布面的最大誤差。距離單位均為毫米。表內雙值依角色右、左手排列。</p>
<table><tr><th>試算</th><th>袖尖角度 °</th><th>袖尖高度差</th><th>局部上翹</th><th>布長誤差</th><th>末五步位移峰值</th><th>穿臂步數</th></tr>''']
    ref=trials['155']['steps'][-1]['tip']
    for k,t in trials.items():
        assert len(t['steps'])==61 and t['armDrift']<=1e-5
        last=t['steps'][-1]
        diff=[p[1]-a[1] for p,a in zip(last['tip'],ref,strict=True)]
        pair=lambda xs:' / '.join(f'{x:.1f}' for x in xs)
        print(k,pair(last['angle']),pair(diff),round(t['peakRise'],2),len(t['hitSteps']))
        html.append(f"""<tr><td>{k}</td><td>{pair(last['angle'])}</td><td>{pair(diff)}</td>
<td>{t['peakRise']:.2f}</td><td>{t['maxLengthError']:.3f}</td><td>{t['endMotion']:.3f}</td><td>{len(t['hitSteps'])}</td></tr>""")
    frames=[18,20,24,34,60]
    html.append('</table><nav><label><input type="checkbox" id="all">顯示中間試算</label>　'+''.join(f'<a href="#f{i}">第 {i} 步</a>' for i in frames)+'</nav>')
    for i in frames:
        html.append(f'<h2 id="f{i}">第 {i} 步</h2>')
        for cam in (0,1,2,7,11):
            html.append('<section>')
            for k in trials:
                src=f'hold217/{k}_{i}_{cam}.jpg' if k in ('155','217') else f'probe{k}/{i}_{cam}.jpg'
                assert (room/src).read_bytes()[:2]==b'\xff\xd8',src
                category='trial' if k not in ('155','223','227') else 'main'
                html.append(f'<figure class="{category}"><figcaption>{k}</figcaption><a href="{src}"><img loading="lazy" src="{src}"></a></figure>')
            html.append('</section>')
    (room/'compareHolds.html').write_text(''.join(html),encoding='utf8')


if __name__=='__main__':
    gallery()
