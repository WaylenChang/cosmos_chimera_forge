"""Compare measured frames, captured geometry and the viewer images separately."""
from cloth207 import room, base, digest
from review192 import load, series
import json
import numpy as np
from statistics import median


def check(folder):
    for d in (base,room):
        assert load(d/folder,'served.json')['studio.js']==digest(d/'studio.js')
        assert load(d/folder,'mount.json')==load(base/'challenge','mount.json')
    assert load(base/folder,'served.json')['amemori_sumiha-astra_fit.glb']==load(room/folder,'served.json')['amemori_sumiha-astra_fit.glb']


def compare(key):
    check(key)
    changes=[]
    times=[]
    for x,y in zip(series(base,key),series(room,key),strict=True):
        assert (x['id'],x['name'],x['duration'])==(y['id'],y['name'],y['duration'])
        a,b=[],[]
        for step,(p,q) in enumerate(zip(x['rows'],y['rows'],strict=True)):
            assert p.keys()==q.keys() and p['t']==q['t']
            a.append(p['fitMs'])
            b.append(q['fitMs'])
            delta=[k for k in p if k!='fitMs' and p[k]!=q[k]]
            if delta:changes.append(dict(name=x['name'],step=step,changed=delta))
        times.append(dict(clip=x['name'],frames=len(a),oldMedian=median(a),newMedian=median(b)))
    print(key,len(changes),changes[:2],times)
    return dict(changes=changes,times=times)


def captures(key):
    check(key)
    a,b=(load(d/key,'result.json')['results'] for d in (base,room))
    rows=[]
    for x,y in zip(a,b,strict=True):
        assert x['motion']==y['motion'] and x['source']==y['source']
        positions=lambda row:np.array([p['points'] for p in row['panels']])
        delta=1000*np.linalg.norm(positions(x)-positions(y),axis=-1)
        assert np.isfinite(delta).all() and delta.shape[0]==4
        assert len(x['pictures'])==len(y['pictures'])==3
        rows.append(dict(name=x['motion'],vertices=int(delta.size),peakMM=float(delta.max()),
                         bodyExact=x['body']==y['body'],materialExact=x.get('material')==y.get('material'),
                         imagesEqual=[p==q for p,q in zip(x['pictures'],y['pictures'])]))
    assert len(rows)==(13 if key=='bowShots' else 2)
    print(key,len(rows),max(r['peakMM'] for r in rows),sum(sum(r['imagesEqual']) for r in rows))
    return rows


if __name__=='__main__':
    result={key:compare(key) for key in ('challenge','faces')}
    pictures={key:captures(key) for key in ('bowShots','hemRoll')}
    result.update(pictures)
    assert sum(t['frames'] for key in ('challenge','faces') for t in result[key]['times'])==162
    result['exactMeasures']=all(not result[k]['changes'] for k in ('challenge','faces'))
    result['exactGeometry']=all(r['bodyExact'] and r['materialExact'] and r['peakMM']==0 for group in pictures.values() for r in group)
    result['exactImages']=all(all(r['imagesEqual']) for group in pictures.values() for r in group)
    (room/'parity207.json').write_text(json.dumps(result,indent=2))
    print('Exact',result['exactMeasures'],result['exactGeometry'],result['exactImages'])

    html=(room/'review.html').read_text(encoding='utf8')
    start='<!-- parity207 -->'
    end='<!-- end-parity207 -->'
    if start in html:
        html=html.split(start)[0]+html.split(end)[1]
    changed=sum(len(result[key]['changes']) for key in ('challenge','faces'))
    matches=sum(sum(r['imagesEqual']) for group in pictures.values() for r in group)
    worst=max(r['peakMM'] for group in pictures.values() for r in group)
    block=start+f"""<h2>布料計算與連續動作比對</h2>
    <p>162 個姿勢中有 {changed} 個姿勢的非耗時量測與 206 版不同。13 個近拍姿勢及 2 組翻滾跟拍的袖布頂點最大位置差為 {worst:.6f} 毫米。45 張輸入截圖中有 {matches} 張檔案完全相同，含替換跟拍前的固定視角。</p>
    <p>下表的中位數包含初始姿勢，後面的摘要則排除初始姿勢。兩次測試都共用瀏覽器，背景工作可能影響耗時。這批資料無法證明能即時播放。</p>
    <article><table><tr><th>動作</th><th>步數</th><th>206 毫秒</th><th>207 毫秒</th></tr>"""
    for key in ('challenge','faces'):
        for r in result[key]['times']:
            block+=f"<tr><td>{r['clip']}</td><td>{r['frames']}</td><td>{r['oldMedian']:.1f}</td><td>{r['newMedian']:.1f}</td></tr>"
    block+='</table></article>'+end
    marker='<h2>袖布橫向拉伸</h2>'
    assert html.count(marker)==1
    (room/'review.html').write_text(html.replace(marker,block+marker),encoding='utf8')
