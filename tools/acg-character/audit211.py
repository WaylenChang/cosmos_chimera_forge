"""Measure changes to final triangle pairs, sewn edges and material paths."""
import sys
if __name__=='__main__' and sys.argv[1:]==['212']:
    from cloth212 import room,base
else:
    from cloth211 import room,base
from audit209 import read,lengths,audit
from folds209 import bound
import numpy as np
import json


def measure():
    names,p,d,ids=read(base)
    more,q,e,other=read(room)
    if names!=more or ids!=other:
        raise ValueError('Unequal pose or triangle selection')
    def grid(a):
        return a.reshape(len(names),4,41,57,3)
    def segments(a):
        return lengths(np.diff(grid(a),axis=2))
    def width(a):
        return lengths(np.diff(grid(a),axis=3)).sum(axis=-1)
    data=json.loads((base/'bowShots/result.json').read_bytes())
    cut=np.asarray([[src[:2337*3] for src in r['source']] for r in data['results']]).reshape(p.shape)
    a,b=(1000*(width(sheet)-width(cut)) for sheet in (p,q))
    delta=np.abs(b)-np.abs(a)
    report=dict(maxWarpDeltaMM=float(np.abs(segments(p)-segments(q)).max()*1000),
                maxSeamTravelMM=float(lengths(grid(p-q)[:,:,[0,-1]]).max()*1000),
                worstWidthIncreaseMM=float(delta.max()),widthImproved=int((delta<-.001).sum()),
                widthWorse=int((delta>.001).sum()),wall=audit(base,room))
    if report['maxWarpDeltaMM']>.001 or report['maxSeamTravelMM']>1e-5 or report['widthWorse']:
        raise ValueError('Material path drift')
    folds=[bound(folder) for folder in (base,room)]
    for key in ['over120','impossible','seam']:
        values=[np.array([[v[key] for v in x[name]] for name in names]) for x in folds]
        report[key]=dict(before=int(values[0].sum()),after=int(values[1].sum()),
                         increased=[(names[i],int(j),int(values[1][i,j]-values[0][i,j]))
                                    for i,j in zip(*np.where(values[1]>values[0]))])
    report['folds']=folds
    (room/'folds.json').write_text(json.dumps(report,indent=2))
    print({k:v for k,v in report.items() if k not in ('wall','folds')})
    for key in ['thin','opposed','reversed']:
        print(key,{k:v for k,v in report['wall'][key].items() if k!='byRow'})
    return report


def annotate(r):
    review=room/'review.html'
    html=review.read_text(encoding='utf8')
    marker='<h2>袖布橫向拉伸</h2>'
    start,end='<!--fold211-->','<!--/fold211-->'
    if start in html:
        html=html.split(start)[0]+html.split(end)[1]
    table=start+'<h2>局部彎曲與厚度</h2><p>13 個近拍逐一比對相鄰三角形，包含兩片布交接處。折角超過 120 度是觀察指標。若兩面投影厚度比例之和的理論上限低於 1，在目前形狀下，至少一面無法維持一半的投影厚度。</p>'
    table+='<article><table><tr><th>項目</th><th>210 版</th><th>211 版</th><th>增加的位置（片組從 0 起）</th></tr>'
    for key,label in [('over120','折角超過 120 度'),('impossible','厚度受限的相鄰面對'),('seam','其中位於接縫')]:
        d=r[key]
        inc='、'.join(f'{name} [{side}] +{amount}' for name,side,amount in d['increased'])
        table+=f'<tr><td>{label}</td><td>{d["before"]}</td><td>{d["after"]}</td><td>{inc or "—"}</td></tr>'
    table+='</table></article>'
    table+=f'<p>縱向單段布長最大變化 {r["maxWarpDeltaMM"]:.6f} 毫米，接縫最大位移 {r["maxSeamTravelMM"]:.6f} 毫米。橫向偏差減少超過 0.001 毫米的有 {r["widthImproved"]} 列，增加的有 {r["widthWorse"]} 列。<a href="folds.json">逐姿勢量測</a></p>'+end
    table=table.replace('211 版',room.name[-3:]+' 版')
    if html.count(marker)!=1:
        raise ValueError('Missing review section')
    review.write_text(html.replace(marker,table+marker),encoding='utf8')


if __name__=='__main__':
    annotate(measure())
