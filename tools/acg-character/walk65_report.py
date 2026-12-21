"""Render the complete paired walk comparison locally beside the raw evidence."""
from html import escape
import json
from compare_walk65 import BASE,compare

import sys
tag=sys.argv[1] if len(sys.argv)>1 else '65e'
assert tag in ('65e','65f')
root=BASE/('hang61walk'+tag)
compare(tag)
summary=json.loads((root/'walk.json').read_bytes())
html=['''<!doctype html><meta charset="utf-8"><title>Walking · 64a / 65e</title>
<style>
body{font:16px system-ui;color:#162637;background:#f4f5f6;max-width:1100px;margin:3em auto;padding:0 1em}
section{background:white;padding:1.2em;margin:1em 0}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
td,th{text-align:right;border-bottom:1px solid #d8dce0;padding:6px}td:first-child,th:first-child{text-align:left}
em{color:#af4217}b{color:#056657}summary{cursor:pointer;padding:1em 0}img{width:19.7%}
</style><h1>Walking · 64a → 65e</h1>
<p>Three roles, two styles, pack off and on, four phases per state. The same walk clips and simulation peak angles were verified for all six rows. Images show the first phase with equipment.</p>
<p>Counts sum sampled intersecting triangle pairs across numbered pieces. They include intentional attachment contacts. They do not measure penetration depth, hidden skin coverage, continuous collision, or visual acceptance. <a href="walk.csv">Per phase CSV</a> · <a href="walk.json">Peak angles and counts</a></p>''']
for role,data in summary.items():
    html.append('<section><h2>'+escape(role)+'</h2>')
    for style,peaks in data['peaks_radians'].items():
        html.append('<h3>'+style+'</h3>')
        for i in range(5):
            path=role+'/'+role+'-'+style+'-137-'+str(i)+'.jpg'
            assert (root/path).stat().st_size>1000
            html.append(f'<a href="{path}"><img src="{path}"></a>')
        html.append('<details><summary>Peak angle in degrees · both versions</summary>'+escape(' · '.join(f'{k} {v*57.29578:.2f}°' for k,v in peaks.items()))+'</details>')
    for title,sign in [('Fewer cuts',-1),('More cuts',1),('Unchanged',0)]:
        html.append(f'<details open><summary>{title}</summary><table><tr><th>Parts<th>64a<th>65e<th>Change</tr>')
        for k,(a,b) in sorted(data['pairs'].items(),key=lambda e:-abs(e[1][0]-e[1][1])):
            if (b>a)-(b<a)!=sign:continue
            tag='em' if b>a else 'b' if a>b else 'span'
            html.append(f'<tr><td>{escape(k.replace("|"," / "))}<td>{a}<td>{b}<td><{tag}>{b-a:+}</{tag}></tr>')
        html.append('</table></details>')
    html.append('</section>')
(root/'index.html').write_text('\n'.join(html).replace('65e',tag),encoding='utf8')
