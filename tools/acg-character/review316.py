"""Build a local, offline review of the two bounded 316 runs."""
import csv,json,html
from compare316 import root,read
from focus316 import groups,schedule
def build():
    folders=[root/('focus316_'+group) for group in groups]
    old={c['name']:c for c in read(root/'rain82cloth315/survey315') if c['name'][4:] in set().union(*groups.values())}
    page=['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森 316 局部回歸</title>
<style>body{background:#f4f3ef;color:#222c39;margin:4% auto;width:min(1160px,94%);font:16px/1.65 system-ui}h1,h2{letter-spacing:.03em}section{padding:1.4rem;background:white;margin:2rem 0}table{width:100%;font-variant-numeric:tabular-nums;border-collapse:collapse}td,th{padding:.45rem;border-bottom:1px solid #eee;text-align:right}th{background:#edf1f4}a,.better{color:#00715c}.worse{color:#b12e16}summary{cursor:pointer;padding:.7rem 0}img{width:100%;max-width:100%;background:black}p{max-width:72ch}small{color:#526578}</style>
<small>AMEMORI　/　315 → 316　/　LOCAL</small><h1>雨森・外裙避碰後的伸長</h1>
<p>六個動作從開頭推進 225 個姿勢，在 30 個重點姿勢檢查穿戴結果。各欄左為 315，右為 316。翻面與反向以三角面計，穿腿以相交紀錄計。相同值只列一次。正伸長與寬度絕對誤差分開統計。</p>''']
    def values(r):
        return [r['extension']['Over skirt'],max(r['pieces']['Front_banner'][:2]),*[sum(p[k] for p in r['pieces'].values()) for k in (4,5)],sum(len(h) for _,h in r['thighs']),sum(map(len,r['hits']))]
    def cell(a,b):
        x,y=(str(v) if isinstance(v,int) else f'{v:.3f}' for v in (a,b))
        if x==y:return '<td>'+x+'</td>'
        return '<td class="'+('worse' if b>a else 'better')+'">'+x+' → '+y+'</td>'
    for group,folder in zip(groups,folders):
        timing=json.loads((folder/'timing.json').read_text())
        assert timing['plan']==schedule(groups[group])
        data=list(read(folder))
        assert len(data)==len(timing['plan'])
        page.append(f"<h2>{'首輪' if group=='first' else '延伸'} · {timing['seconds']:.1f} 秒</h2><a href='../{folder.name}/delta.csv'>逐片差異 CSV</a>")
        with (folder/'delta.csv').open() as f:deltas=list(csv.DictReader(f))
        for c,(idx,name,steps,total) in zip(data,timing['plan']):
            assert name==c['name'] and steps==[r['step'] for r in c['rows']] and c['advanced']==total
            changes=[d for d in deltas if d['clip']==name]
            page.append(f'<section><h2>{name} · {total} 步</h2><table><tr><th>步</th><th>外裙伸長 mm</th><th>前掛裙縱向誤差 mm</th><th>翻面</th><th>反向</th><th>穿腿</th><th>袖穿臂</th></tr>')
            for r in c['rows']:
                i=r['step']
                prev=old[name]['rows'][i]
                page.append(f'<tr><td>{i}</td>'+''.join(cell(x,y) for x,y in zip(values(prev),values(r)))+'</tr>')
            page.append('</table>')
            for bad in (True,False):
                items=sorted([d for d in changes if (float(d['delta'])>0)==bad],key=lambda d:-abs(float(d['delta'])))
                if not items:continue
                page.append(f"<details><summary>{'增加' if bad else '減少'} · {len(items)} 項</summary><table><tr><th>步</th><th>部位</th><th>指標</th><th>315 → 316</th></tr>")
                for d in items:
                    page.append('<tr>'+''.join('<td>'+html.escape(d[k])+'</td>' for k in ('step','piece','metric'))+cell(float(d['315']),float(d['sample']))+'</tr>')
                page.append('</table></details>')
            page.append('<details><summary>穿戴圖・由左至右為第 '+', '.join(map(str,steps))+' 步</summary>')
            if group=='first':page.append(f'<p>315 固定鏡頭</p><img loading="lazy" src="../focus315_first/{idx}.jpg">')
            else:page.append(f'<a href="../rain82cloth315/survey315/{idx}.jpg">315 原圖採五個等分時間點，與下圖步數不同</a>')
            page.append(f'<p>316 固定鏡頭與前掛裙近景</p><img loading="lazy" src="../{folder.name}/{idx}.jpg"></details></section>')
    (folders[-1]/'review.html').write_text(''.join(page)+'</html>',encoding='utf8')
if __name__=='__main__':build()
