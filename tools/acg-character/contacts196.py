"""Inspect all contact changes with measured shell displacement and paired lining."""
from cloth196 import room
from cloth195 import room as base
from review192 import load,captured_hits
import json,base64
import numpy as np


def collect(d,tags):
    out={}
    for tag in tags:
        for file in ['mount.json','served.json']:
            assert load(d/tag,file)==load(d/'challenge',file)
        contact=captured_hits(d/tag)
        for r in load(d/tag,'result.json')['results']:
            k=r['motion']
            assert k not in out
            out[k]=(r,contact[k])
    return out


def contact_study():
    original=collect(base,['bowShots','bowControl'])
    current=collect(room,['bowShots'])
    assert original.keys()==current.keys() and len(current)==13
    changes={}
    photos=''
    for k in sorted(original):
        x,h=original[k]
        y,g=current[k]
        assert x['body']==y['body'] and x['source']==y['source']
        points=lambda r:np.array([p['points'] for p in r['panels']])
        a,b=points(x),points(y)
        motion=(b-a).reshape(4,2,41,57,3)*1000
        shift=np.linalg.norm(motion,axis=-1)
        drift=np.linalg.norm(motion-motion[:,0:1,0:1],axis=-1)
        if not any(h):
            assert shift.max()==0
            continue
        assert drift.max()<.001
        changes[k]=dict(before=h,after=g,peak=shift.max(axis=(1,2,3)).tolist(),nonRigid=float(drift.max()))
        photos+=f'<h2>{k}</h2><p>最大移動 {shift.max():.3f} 毫米，同一布線的位移差 {drift.max():.6f} 毫米。</p>'
        for version,r,hits in [(195,x,h),(196,y,g)]:
            photos+=f'<b>{version} · 相交三角形 {sum(hits)}</b><section>'
            for i,pic in enumerate(r['pictures']):
                assert pic.startswith('data:image/jpeg;base64,') and len(pic)>4000
                name=f'{version}_{k}_{i}.jpg'
                (room/'bowShots'/name).write_bytes(base64.b64decode(pic.split(',')[1]))
                photos+=f'<img src="{pic}" alt="{name}">'
            photos+='</section>'
    assert len(changes)==4 and sum(sum(x['before']) for x in changes.values())==11
    print(changes)
    (room/'contacts.json').write_text(json.dumps(changes,indent=2))
    return '<h1>手臂接觸修正 · 195 與 196 版</h1><p>四個穿臂姿勢的逐片比較。另九個配對姿勢的袖布座標完全相同。<a href="contacts.json">位移與穿臂明細</a></p>'+photos


if __name__=='__main__':
    report=room/'review.html'
    html=report.read_text(encoding='utf8').split('<h1>手臂接觸修正')[0].removesuffix('</html>')
    page=html+contact_study()+'</html>'
    assert page.count('<img ')==90
    report.write_text(page,encoding='utf8')
