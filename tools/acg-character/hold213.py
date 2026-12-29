"""Matched mining comparison. Keep the 155 hold and its camera definitions fixed."""
from cloth213 import ROOT,room,base,digest
from pathlib import Path
import json,base64
import numpy as np

import sys
if __name__=='__main__' and sys.argv[1:]==['214']:
    from cloth214 import room
elif __name__=='__main__' and sys.argv[1:]==['215']:
    from cloth215 import room
elif __name__=='__main__' and sys.argv[1:]==['217']:
    from cloth217 import room
elif __name__=='__main__' and sys.argv[1:]==['223']:
    from cloth223 import room
elif __name__=='__main__' and sys.argv[1:]==['227']:
    from cloth227 import room
elif __name__=='__main__' and sys.argv[1:]==['231']:
    from cloth231 import room
elif __name__=='__main__' and sys.argv[1:]==['237']:
    from cloth237 import room
elif __name__=='__main__' and sys.argv[1:]==['238']:
    from cloth238 import room
elif __name__=='__main__' and sys.argv[1:]==['240']:
    from cloth240 import room
elif __name__=='__main__' and sys.argv[1:]==['242']:
    from cloth242 import room
control=ROOT/'rain82drape155'
out=room/('hold'+room.name[-3:])
folders=[control,base,room]
def read(folder):
    path=folder/('settle' if folder==control else 'hold213' if folder==base else 'hold'+folder.name[-3:])
    served=json.loads((path/'served.json').read_bytes())
    if served['studio.js']!=digest(folder/'studio.js') or served['amemori_sumiha-astra_fit.glb']!='0d23a4d257b1a701bd5e5a8223532691172840f27d1b303979e42b1cf990f2f1':
        raise ValueError('Unexpected served file')
    if digest(folder/'mineHold.js')!=digest(control/'mineHold.js'):
        raise ValueError('Probe drift')
    data=json.loads((path/'result.json').read_bytes())
    if [r['j'] for r in data['results']]!=list(range(61)):
        raise ValueError('Missing hold steps')
    return data

def norm(v):
    return np.linalg.norm(v,axis=-1)

def measure(data,ref):
    rows=data['results']
    if data['bind']!=ref['bind'] or any(abs(r['dt']-1/30)>1e-6 for r in rows):
        raise ValueError('Cut or timing mismatch')
    bones=np.array([r['bones'] for r in rows])
    drift=np.max(np.abs(bones-[r['bones'] for r in ref['results']]))
    if drift>1e-5:
        raise ValueError(('Arm motion drift',drift))
    p=1000*np.array([r['points'] for r in rows])
    cut=1000*np.array(data['bind'])
    arc=norm(np.diff(p,axis=2)).sum(axis=2)
    target=norm(np.diff(cut,axis=1)).sum(axis=1)
    gap=1000*np.array([r['gap'] for r in rows])
    tips=p[:,::2,-1]
    travel=norm(np.diff(tips,axis=0))
    rise=np.maximum(0,np.diff(p[:,:,7:,1],axis=2)).sum(axis=2)
    seam=norm(p[:,::2,-1]-p[:,1::2,-1])
    lean=p[:,::2,-1]-p[:,::2,27]
    angle=np.degrees(np.arctan2(norm(lean[:,:,[0,2]]),-lean[:,:,1]))
    edge=np.diff(p[:,:,7:],axis=2)
    unit=edge/np.maximum(norm(edge)[...,None],1e-12)
    turns=np.degrees(np.arccos(np.sum(unit[:,:,1:]*unit[:,:,:-1],axis=-1).clip(-1,1)))
    def at(i):
        return dict(angle=angle[i].tolist(),rise=rise[i].tolist(),turn=turns[i].max(axis=1).tolist(),
                    arcError=(arc[i]-target).tolist(),tip=tips[i].tolist())
    return dict(armDrift=float(drift),seam=float(seam.max()),minGap=float(gap.min()),maxGap=float(gap.max()),
                hitSteps=[r['j'] for r in rows if any(r['hits'])],maxLengthError=float(np.max(np.abs(arc-target))),
                peakRise=float(rise[18:].max()),endMotion=float(travel[-5:].max()),
                peakAfterStop=travel[18:].max(axis=0).tolist(),pathAfterStop=travel[18:].sum(axis=0).tolist(),
                steps=[at(i) for i in range(len(rows))])

def compare():
    datasets=[read(folder) for folder in folders]
    summaries={folder.name[-3:]:measure(data,datasets[0]) for folder,data in zip(folders,datasets)}
    for name,r in summaries.items():
        print(name,'angle',np.round(r['steps'][-1]['angle'],2),'rise',round(r['peakRise'],3),
              'motion',round(r['endMotion'],3),'path',np.round(r['pathAfterStop'],2),'hits',r['hitSteps'][:8])
    (out/'hold.json').write_text(json.dumps(summaries,indent=2,allow_nan=False))
    gallery(datasets,summaries)

def gallery(datasets,summaries):
    html=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森 · 採礦停頓</title>
    <style>body{font:16px/1.6 system-ui;background:#142029;color:#e6f1fa;margin:2em auto;max-width:1100px}
    article{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}img{width:100%;display:block}td,th{padding:8px;text-align:right;border-bottom:1px solid #47607a}a{color:#8ed6fa}summary{cursor:pointer}header{position:sticky;top:0;background:#142029;padding:8px;text-align:center}small{color:#b4cddb}</style>
    <h1>雨森 · 採礦停頓與袖尖回擺</h1>
    <p>第 18 步固定角色姿勢，布料持續解算至第 60 步。角度取外緣第 27 列至袖尖相對鉛直向下的夾角。左右順序依原始袖片。上翹量累加第 7 列以下所有往上的邊。長度與位移單位為毫米。</p>
    <table><tr><th>版本</th><th>末步偏角（度）</th><th>停頓後路徑長</th><th>最後五步最大位移</th><th>上翹峰值</th><th>外緣長度最大誤差</th><th>穿臂步數</th></tr>''']
    for name,r in summaries.items():
        pair=lambda a:' / '.join(f'{x:.2f}' for x in a)
        html.append(f'<tr><td>{name}</td><td>{pair(r["steps"][-1]["angle"])}</td><td>{pair(r["pathAfterStop"])}</td><td>{r["endMotion"]:.3f}</td><td>{r["peakRise"]:.2f}</td><td>{r["maxLengthError"]:.3f}</td><td>{len(r["hitSteps"])}</td></tr>')
    html.append('</table><p><a href="hold.json">查看逐步量測</a></p><header><article><b>155</b><b>212</b><b>213</b></article></header>')
    for step in datasets[0]['pictures']:
        html.append(f'<h2>第 {step} 步</h2>')
        for i in [11,0,1,2,12,13,14,3,4,5,6,7,8,9,10]:
            if i==12:html.append('<details><summary>其他固定鏡位與局部視角</summary>')
            html.append('<article>')
            for name,data in zip(summaries,datasets):
                photo=data['pictures'][step][i]
                payload=base64.b64decode(photo.split(',',1)[1],validate=True)
                if not payload.startswith(b'\xff\xd8') or not payload.endswith(b'\xff\xd9'):
                    raise ValueError('Invalid photograph')
                path=out/f'{name}_{step}_{i}.jpg'
                path.write_bytes(payload)
                if path.read_bytes()!=payload:raise IOError(path)
                html.append(f'<img loading="lazy" src="{path.name}" alt="{name} 第 {step} 步">')
            html.append('</article>')
        html.append('</details>')
    (out/'review.html').write_text(''.join(html).replace('<b>213</b>',f'<b>{room.name[-3:]}</b>')+'</html>',encoding='utf8')


if __name__=='__main__':
    compare()
