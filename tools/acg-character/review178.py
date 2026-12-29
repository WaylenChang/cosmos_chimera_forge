"""Build the matched 175 / 178 review and retain 177 as a local control."""
from cloth178 import room,base
from local177 import local,control
from review177 import build
from review167 import load
import json


def main():
    rows={d.name[-3:]:local(d) for d in (control,base,room)}
    (room/'faces/local.json').write_text(json.dumps(rows,indent=2))
    for key in ['localPct','p95Stretch','maxStretch']:
        delta=[(y[key]-x[key],y['motion'],y['panel']) for x,y in zip(rows['175'],rows['178'],strict=True)]
        print(key,len([d for d in delta if d[0]>1e-6]),max(delta),min(delta))
    build(room,control)
    table='<h2>三個動作分開比較</h2><table><tr><th>版本</th><th>動作</th><th>最大橫向誤差 mm</th><th>實際面積最大偏差</th><th>朝向相反</th><th>厚度不足</th></tr>'
    for d in (control,base,room):
        summary=load(d/'faces','audit.json')
        for clip in load(d/'faces','result.json'):
            faces=[w for r in clip['rows'] for w in r['walls']]
            key=clip['name']
            peak=max(abs(w['areaPct']) for w in faces)
            opposed=sum(w['opposed'] for w in faces)
            thin=sum(w['thin'] for w in faces)
            table+=f"""<tr><td>{d.name[-3:]}</td><td>{key}</td><td>{summary[key]['peaks']['width'][0]:.2f}</td><td>{peak:.2f}%</td><td>{opposed}</td><td>{thin}</td></tr>"""
    table+='</table><p>下面的歷史量測使用另一條對角線，請分開比較。橫向拉伸、急摺與局部厚度仍未達標。</p>'
    p=room/'review.html'
    p.write_text(p.read_text(encoding='utf8').replace('<article>',table+'<article>',1),encoding='utf8')


if __name__=='__main__':
    main()
