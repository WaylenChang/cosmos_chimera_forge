"""Check 317 mounted samples against the same sparse windows of 316."""
from compare316 import read,root
from focus316 import schedule
import csv,json,sys,html
from collections import Counter
groups={'bend':['getup','dodge_miss'],'low':['defeated','pet_s']}
def compare(group):
    folder=root/('focus317_'+group)
    control='focus316_'+('first' if group=='bend' else 'extra')
    old={c['name']:c for c in read(root/control)}
    plan=schedule(groups[group])
    clips=list(read(folder))
    changes=[]
    page=[]
    def record(piece,metric,x,y,eps=0):
        if abs(x-y)>eps:changes.append([name,i,piece,metric,x,y,y-x])
    def summary(r):
        p=list(r['pieces'].values())
        return [sum(t[k] for t in p) for k in (4,5)]+[sum(len(h) for _,h in r['thighs']),sum(map(len,r['hits'])),r['extension']['Over skirt'],max(max(t[:2]) for t in p)]
    def pair(x,y):
        fmt=lambda v:str(v) if isinstance(v,int) else f'{v:.3f}'
        if fmt(x)==fmt(y):return '<td>'+fmt(x)+'</td>'
        return '<td class="'+('up' if y>x else 'down')+'">'+fmt(x)+' → '+fmt(y)+'</td>'
    for c,(idx,name,steps,total) in zip(clips,plan):
        ref=old[name]
        assert ref['id']==c['id'] and c['advanced']==ref['advanced']==total and steps==[r['step'] for r in c['rows']]
        page.append(f'<section><h2>{name}</h2><table><tr><th>步</th><th>翻面</th><th>內外反向</th><th>穿腿</th><th>袖穿臂</th><th>外裙伸長 mm</th><th>最大縱向誤差 mm</th></tr>')
        for a,b in zip(ref['rows'],c['rows'],strict=True):
            i=b['step']
            assert (a['step'],a['t'])==(i,b['t']) and a['pieces'].keys()==b['pieces'].keys()
            print(name,i,summary(a)[:4],summary(b)[:4])
            page.append(f'<tr><td>{i}</td>'+''.join(pair(x,y) for x,y in zip(summary(a),summary(b)))+'</tr>')
            for piece,p in a['pieces'].items():
                for k,key in enumerate(['warp','innerWarp','absWidth','innerAbsWidth','reverse','opposed','gauge']):
                    record(piece,key,p[k],b['pieces'][piece][k],0 if k in (4,5) else .001)
            for key,x in a['extension'].items():record(key,'extension',x,b['extension'][key],.001)
            for piece in sorted(set(dict(a['thighs']))|set(dict(b['thighs']))):
                x,y=[{tuple(h) for h in dict(r['thighs']).get(piece,[])} for r in (a,b)]
                record(piece,'thigh',len(x),len(y))
                for side,face in sorted(x^y):record(piece,side+str(face),int((side,face) in x),int((side,face) in y))
            for k,(x,y) in enumerate(zip(a['hits'],b['hits'],strict=True)):
                record('sleeve'+str(k),'arm',len(x),len(y))
        page.append('</table>')
        contacts=Counter((d[1],d[2],d[-1]) for d in changes if d[0]==name and 'Leg' in d[3])
        if contacts:
            page.append('<details><summary>穿腿紀錄變動・按裁片與步數</summary><table><tr><th>步</th><th>裁片</th><th>消失</th><th>新增</th><th>淨變動</th></tr>')
            for step,piece in sorted({(k[0],k[1]) for k in contacts}):
                removed,added=contacts[step,piece,-1],contacts[step,piece,1]
                page.append(f'<tr><td>{step}</td><td>{piece}</td><td>{removed}</td><td>{added}</td><td>{added-removed:+}</td></tr>')
            page.append('</table></details>')
        worse=sorted([d for d in changes if d[0]==name and d[-1]>0 and 'Leg' not in d[3]],key=lambda d:-d[-1])
        if worse:
            page.append('<details><summary>誤差增加・超過 0.001 mm 或計數增加</summary><table><tr><th>步</th><th>部位</th><th>指標</th><th>316 → 317</th></tr>')
            for _,step,piece,key,x,y,_ in worse:
                label={'innerWarp':'內面縱向誤差','absWidth':'外面寬度絕對誤差','innerAbsWidth':'內面寬度絕對誤差','extension':'正伸長'}.get(key,key)
                page.append(f'<tr><td>{step}</td><td>{piece}</td><td>{label}</td>'+pair(x,y)+'</tr>')
            page.append('</table></details>')
        page.append('<details><summary>同角度穿戴圖・左至右第 '+', '.join(map(str,steps))+' 步</summary>')
        for lab,src in [('316',control),('317',folder.name)]:
            page.append(f'<p>{lab}</p><a href="../{src}/{idx}.jpg"><img loading="lazy" src="../{src}/{idx}.jpg"></a>')
        page.append('</details></section>')
    with (folder/'delta.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['clip','step','piece','metric','316','317','delta'])
        w.writerows(changes)
    bad=[d for d in changes if d[-1]>0 and 'Leg' not in d[3]]
    print('Increases',Counter(d[3] for d in bad))
    for key in set(d[3] for d in bad):print(max((d for d in bad if d[3]==key),key=lambda d:d[-1]))
    return ''.join(page)+f'<a href="../{folder.name}/delta.csv">逐片差異與相交面 CSV</a>'
def report():
    page='''<!doctype html><html lang="zh-Hant"><meta charset=utf-8><title>雨森 317</title>
<style>body{font:16px/1.7 system-ui;background:#f6f4ef;color:#283544;max-width:1100px;margin:3em auto}section{padding:1.4em;background:white;margin:1.4em 0}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:.5em;border-bottom:1px solid #ddd}summary{padding-top:1em;cursor:pointer}.down,a{color:#017765}.up{color:#b22d11}img{width:100%}</style><h1>雨森 316 → 317　深屈腿檢查</h1><p>按原裝備與完整時間步進。只量測列出的姿勢，相同值只列一次。翻面與反向按三角面計，穿腿按相交紀錄計。展開各組圖片可看固定鏡頭與跟隨近景。</p>'''
    for group in groups:
        folder=root/('focus317_'+group)
        info=json.loads((folder/'timing.json').read_text())
        assert info['plan']==schedule(groups[group]) and len(list(read(folder)))==len(groups[group])
        page+=f"<h2>耗時 {info['seconds']:.1f} 秒</h2>"+compare(group)
    (root/'focus317_low/review.html').write_text(page+'</html>',encoding='utf8')
if __name__=='__main__':
    if len(sys.argv)>1:compare(sys.argv[1])
    else:report()
