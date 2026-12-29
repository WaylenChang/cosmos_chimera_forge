"""Report the three prior penetration cases without hiding new ones."""
from cloth215 import base,room,digest
from cloth212 import room as control
from review186 import series
import json

out=room/'risk215'
def risk(room=room,base=base):
    version_id=int(room.name[-3:])
    prev=int(base.name[-3:])
    out=room/f'risk{version_id}'
    current=json.loads((out/'result.json').read_bytes())
    if len(current)!=3 or len({x['name'] for x in current})!=3:
        raise ValueError('Incomplete coverage')
    trials={c['name']:c for c in current}
    before=[{c['name']:c for key in ['challenge','faces'] for c in series(d,key)} for d in [control,base]]
    served=json.loads((out/'served.json').read_bytes())
    if served['studio.js']!=digest(room/'studio.js') or served['amemori_sumiha-astra_fit.glb']!=digest(control/'amemori_sumiha.glb'):
        raise ValueError('Unexpected probe')
    data=[]
    for name,trial in trials.items():
        ds=[d[name] for d in before]+[trial]
        for i,frames in enumerate(zip(*(d['rows'] for d in ds),strict=True)):
            if len({row['t'] for row in frames})!=1:raise ValueError('Unmatched pose')
            for j in range(4):
                metrics=[]
                for r in frames:
                    wall=r['walls'][j]
                    metrics.append(dict(hits=len(r['hits'][j]),length=r['panels'][j][1],gap=r['panels'][j][4],
                                        width=max(map(abs,r['strain'][j][:2])),area=abs(wall['areaPct']),
                                        thin=wall['thin'],reversed=wall['reversed'],opposed=wall['opposed'],
                                        peak=wall['travel']['peak']))
                data.append(dict(motion=name,step=i,panel=j,metrics=metrics))
    (out/'paired.json').write_text(json.dumps(data,indent=2))
    html=['''<!doctype html><meta charset="utf-8"><title>雨森 · 接觸回歸檢查</title>
<style>body{font:16px/1.6 system-ui;max-width:1000px;margin:5vh auto;background:#15202b;color:#e8f3fa}td,th{padding:8px 12px;text-align:right;border-bottom:1px solid #345}a{color:#ace}</style>
<h1>雨森 · 接觸回歸檢查</h1><p>三個曾出現穿臂的動作，逐步檢查四片袖布。布長、橫向偏差、間距誤差與單步位移取最大值，單位為毫米。穿臂與薄點按三角形累計。步數與片號從 0 起算。</p>''']
    for name in trials:
        subset=[r for r in data if r['motion']==name]
        html.append(f'<h2>{name} · {len(subset)//4} 步</h2><table><tr><th>版本</th><th>穿臂</th><th>縱向</th><th>橫向</th><th>間距</th><th>位移</th><th>薄點</th><th>面積偏差 %</th></tr>')
        for i,version in enumerate([212,prev,version_id]):
            vals=[r['metrics'][i] for r in subset]
            peaks=[max(r[k] for r in vals) for k in ['length','width','gap','peak']]
            hits=sum(r['hits'] for r in vals)
            thin=sum(r['thin'] for r in vals)
            area=max(r['area'] for r in vals)
            html.append(f'<tr><td>{version}</td><td>{hits}</td>'+''.join(f'<td>{v:.5f}</td>' for v in peaks)+f'<td>{thin}</td><td>{area:.3f}</td></tr>')
            print(name,version,hits,*[round(x,4) for x in peaks],thin,round(area,3))
        html.append('</table>')
        bad=[f'{r["step"]}/{r["panel"]}' for r in subset if r['metrics'][2]['hits']]
        html.append(f'<p>{version_id} 版穿臂步數與片號　'+('、'.join(bad) or '無')+'</p>')
        for k,label in [('width','橫向偏差'),('peak','最大單步位移'),('thin','薄點')]:
            larger=[(r['metrics'][2][k]-r['metrics'][1][k],r['step'],r['panel']) for r in subset if r['metrics'][2][k]>r['metrics'][1][k]+1e-6]
            if larger:
                delta,step,part=max(larger)
                html.append(f'<p>{label}相較 {prev} 版增加 {len(larger)} 筆。第 {step} 步第 {part} 片增幅最大，增加 {delta:.3f}。</p>')
    html.append('<p><a href="paired.json">逐姿勢逐片量測</a> · <a href="result.json">原始紀錄</a></p>')
    (out/'review.html').write_text(''.join(html),encoding='utf8')


if __name__=='__main__':
    risk()
