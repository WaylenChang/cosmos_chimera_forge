from cloth182 import room,base
from review181 import report
import json


def summary(room,base):
    report(room,base)
    rows=json.loads((room/'faces/edges.json').read_text())
    table='<h2>十個取樣姿勢 · 布邊長度</h2><table><tr><th>版號</th><th>方向</th><th>最長倍率</th><th>超過兩倍</th><th>平均絕對誤差 mm</th></tr>'
    for key,d in [('before',base),('after',room)]:
        for axis,title in [('warp','縱向'),('weft','橫向')]:
            parts=[r[key] for r in rows if r['direction']==axis]
            assert len(parts)==40
            table+=f"""<tr><td>{d.name[-3:]}</td><td>{title}</td><td>{max(r['peakRatio'] for r in parts):.2f}</td><td>{sum(r['overTwice'] for r in parts)}</td><td>{sum(r['meanMm'] for r in parts)/len(parts):.3f}</td></tr>"""
    page=room/'review.html'
    page.write_text(page.read_text(encoding='utf8').replace('<article>',table+'</table><article>',1),encoding='utf8')


if __name__=='__main__':
    summary(room,base)
