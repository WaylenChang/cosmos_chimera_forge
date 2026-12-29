"""Compare seam lengths in the actual shell, alongside the full-motion metrics."""
import mountedStudies as mounted_studies
from cloth203 import room as control
from cloth204 import room as local
from cloth205 import room as distributed
from cloth206 import room as bounded
from review192 import load, series
from signed202 import signed
import json
import sys
import re
import numpy as np


def seam(folder):
    data=load(folder/'bowShots','result.json')
    result={}
    for row in data['results']:
        pts=np.asarray([p['points'][:2337] for p in row['panels']]).reshape(4,41,57,3)
        rest=np.asarray([p[:2337*3] for p in row['source']]).reshape(4,41,57,3)
        ends=pts[:,[0,40]]
        gap=1000*np.linalg.norm(ends[::2]-ends[1::2],axis=-1).max()
        assert gap<.001
        def widths(p):
            return 1000*np.linalg.norm(np.diff(p,axis=2),axis=-1).sum(axis=2)
        errors=widths(pts)-widths(rest)
        result[row['motion']]=dict(separation=gap,root=errors[:,0].tolist(),hem=errors[:,40].tolist(),
                                maxRow=np.abs(errors).argmax(axis=1).tolist())
    assert len(result)==13
    return result


def compare(folder,control=control):
    rows=[]
    lower=[]
    for key in ('challenge','faces'):
        for a,b in zip(series(control,key),series(folder,key),strict=True):
            assert a['name']==b['name']
            for i,(x,y) in enumerate(zip(a['rows'],b['rows'],strict=True)):
                assert x['t']==y['t'] and x['bottoms'].keys()==y['bottoms'].keys()
                for part,new in y['bottoms'].items():
                    old=x['bottoms'][part]
                    assert old[2]==new[2] and new[0]<.01 and new[1]<.001
                    if old!=new:
                        lower.append(dict(motion=a['name'],step=i,part=part,old=old,new=new,
                                          delta=max(abs(p-q) for p,q in zip(old,new))))
        rows+=signed(key,folder,control)
    assert len(rows)==648
    print("Lower equality",not lower,len(lower),max((r['delta'] for r in lower),default=0))
    (folder/'lower.json').write_text(json.dumps(dict(exact=not lower,changes=lower),indent=2))
    (folder/'signed.json').write_text(json.dumps(rows,indent=2))
    for metric in ('compressionDelta','tensionDelta'):
        print(metric,'increases',sum(r[metric]>1e-6 for r in rows),'decreases',sum(r[metric]<-1e-6 for r in rows))
        for pick in (max,min):
            r=pick(rows,key=lambda r:r[metric])
            print(r['motion'],r['step'],r['panel'],round(r[metric],4))
    data={d.name:seam(d) for d in (control,folder)}
    for d,r in data.items():
        print(d,'peak hem',max((max(map(abs,m['hem'])),k) for k,m in r.items()))
        print('Bow step 12',r['chr_atk_bow_cone_12'])
    (folder/'seamLength.json').write_text(json.dumps(data,indent=2))

    report=folder/'review.html'
    html=report.read_text(encoding='utf8')
    images=re.findall('img src="([^"]+)"',html)
    assert len(images)==78 and all((folder/name).is_file() for name in images)
    start='<!-- seam-review -->'
    end='<!-- end-seam -->'
    if start in html:
        html=html.split(start)[0]+html.split(end)[1]
    block=start+'<h2>接縫長度與局部變化</h2><p>相較於裁片原長，正數代表拉伸，負數代表縮短。下表為 13 個近拍姿勢的量測，單位為毫米。</p>'
    block+='<article><table><tr><th>版本</th><th>拉弓第 12 步右袖上緣</th><th>同一步右袖袖口</th><th>全部近拍袖口最大絕對偏差</th><th>接縫最大分離</th></tr>'
    for name,values in data.items():
        shot=values['chr_atk_bow_cone_12']
        peak=max(max(map(abs,row['hem'])) for row in values.values())
        gap=max(row['separation'] for row in values.values())
        block+=f'<tr><td>{name[-3:]}</td><td>{shot["root"][1]:+.2f}</td><td>{shot["hem"][1]:+.2f}</td><td>{peak:.2f}</td><td>{gap:.5f}</td></tr>'
    block+='</table></article><p>以下比較完整六個動作的 648 筆袖片資料。</p>'
    for key,label in [('tensionDelta','拉伸'),('compressionDelta','縮短')]:
        worst=max(rows,key=lambda r:r[key])
        n=sum(r[key]>1e-6 for r in rows)
        block+=f'<p>{label}量增加 {n} 筆。最大增量為 {worst[key]:.2f} 毫米，出現在 {worst["motion"]} 第 {worst["step"]} 步，第 {worst["panel"]} 片。</p>'
    block+=f'<p>下擺與繩帶有 {len(lower)} 筆量測不同，最大差異為 {max((r["delta"] for r in lower),default=0):.6f} 毫米。<a href="lower.json">原始差異</a> · <a href="seamLength.json">接縫數值</a></p>'+end
    marker='<h2>袖布橫向拉伸</h2>'
    assert html.count(marker)==1
    report.write_text(html.replace(marker,block+marker),encoding='utf8')


if __name__=='__main__':
    if sys.argv[1] in mounted_studies.controls:
        compare(*mounted_studies.rooms(sys.argv[1]))
    elif sys.argv[1]=='242':
        from cloth242 import room
        from cloth238 import room as sheet
        compare(room,sheet)
    elif sys.argv[1] in ('237','238','240'):
        from importlib import import_module
        room=import_module('cloth'+sys.argv[1]).room
        from cloth231 import room as sheet
        compare(room,sheet)
    elif sys.argv[1]=='231':
        from cloth231 import room
        from cloth223 import room as sheet
        compare(room,sheet)
    elif sys.argv[1]=='227':
        from cloth227 import room,base
        compare(room,base)
    elif sys.argv[1]=='223':
        from cloth223 import room,base
        compare(room,base)
    elif sys.argv[1]=='217':
        from cloth217 import room,base
        compare(room,base)
    elif sys.argv[1]=='215':
        from cloth215 import room,base
        compare(room,base)
    elif sys.argv[1]=='214':
        from cloth214 import room
        from cloth212 import room as control212
        compare(room,control212)
    elif sys.argv[1]=='213':
        from cloth213 import room,base
        compare(room,base)
    elif sys.argv[1]=='212':
        from cloth212 import room,base
        compare(room,base)
    elif sys.argv[1]=='211':
        from cloth211 import room,base
        compare(room,base)
    elif sys.argv[1]=='210':
        from cloth210 import room,base
        compare(room,base)
    elif sys.argv[1]=='209':
        from cloth209 import room,base
        compare(room,base)
    elif sys.argv[1]=='208':
        from cloth208 import room,base
        compare(room,base)
        from compact208 import finish
        finish()
    else:
        compare({'204':local,'205':distributed,'206':bounded}[sys.argv[1]])
