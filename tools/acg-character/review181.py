"""Compare contact, local stretch and the two original high-strain edges."""
from cloth181 import room,base
from review179 import main
from review180 import compare
from clearance180 import inspect
import json

def report(room=room,base=base):
    main(room,base)
    compare(base,room)
    data={f.name:inspect(f) for f in (base,room)}
    (room/'faces/clearance.json').write_text(json.dumps(data,indent=2))
    html='<h2>跑步第 21 步 · 右袖第 1 片</h2><p>按 179 版定位兩段拉伸最嚴重的布邊。每段取 17 點，計算到手臂三角形表面的最近距離。這項抽樣無法證明全部布面都有足夠間距。</p>'
    html+='<table><tr><th>版本</th><th>布邊起點（列、欄）</th><th>變形後長度 mm</th><th>最小取樣距離 mm</th></tr>'
    for name,rows in data.items():
        for r in rows:
            html+=f"""<tr><td>{name[-3:]}</td><td>{r['start']}</td><td>{r['lengthMm']:.2f}</td><td>{min(r['skinMm']):.2f}</td></tr>"""
    html+='</table><p><a href="faces/edges.json">逐片拉伸與壓縮</a>　<a href="faces/clearance.json">手臂表面取樣</a></p>'
    page=room/'review.html'
    page.write_text(page.read_text(encoding='utf8').replace('<article>',html+'<article>',1),encoding='utf8')


if __name__=='__main__':
    report()
