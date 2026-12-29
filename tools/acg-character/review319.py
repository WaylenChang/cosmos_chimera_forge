"""Build the localized review front page from validated 318 / 319 pairs."""
import csv,json,statistics,math
from PIL import Image
from report319 import collect,root,ref
def build():
    out=root/'focus319_drape'
    trials=collect(['drape','bend','fall'])
    overview=['''<section><p>慢蹲第 39–41 步的紅裙、外裙、前掛裙全部沒有大腿交叉。剩下 50 筆來自 Prayer_slip。三步翻面從 388 增至 1,370，內外反向從 113 增至 246。此版本僅供檢視。</p>
    <table><tr><th>動作</th><th>穿腿</th><th>翻面</th><th>內外反向</th><th>消失</th><th>新增</th><th>相鄰步最大裙襬位移 mm</th></tr>''']
    allpairs=[]
    for name,group in [*trials.items(),('全部',None)]:
        if group:
            a,b,old,new,digest=group
            pairs=list(zip(a['rows'],b['rows'],strict=True))
            allpairs+=pairs
        else:pairs=allpairs
        overview.append(f'<tr><th>{name}</th>')
        for j in (2,0,1):
            x,y=[sum(ref.metrics(p[h])[j] for p in pairs) for h in (0,1)]
            tag='em' if y<x else 'b' if y>x else 'span'
            overview.append(f'<td><{tag}>{x} → {y}</{tag}></td>')
        for h in (0,1):
            count=sum((ref.contacts(p[h])-ref.contacts(p[1-h])).total() for p in pairs)
            overview.append(f'<td>{count}</td>')
        def peak(h):
            return round(max(1000*math.dist(u,v) for p,q in zip(pairs,pairs[1:]) if q[h]['step']==p[h]['step']+1 for k,e in p[h]['extra'].items() if k.startswith('Knife_pleat') for u,v in zip(e['hem'],q[h]['extra'][k]['hem'])),1)
        overview.append(f'<td>{peak(0)} → {peak(1)}</td></tr>' if group else '<td>—</td></tr>')
    overview.append('''</table><p>裙襬位移採用世界座標，包含角色移動。取樣限於指定窗口，無法判定整段回彈。穿腿按裁片、腿別及三角形比對，不代表相交面積。</p></section>''')
    text=(out/'index.html').read_text(encoding='utf8')
    (out/'review.html').write_text(text.replace('</h1>','</h1>'+''.join(overview)),encoding='utf8')
    im=Image.open(out/'111.png')
    im.crop((576,0,1152,1152)).save(out/'pet40.png')
    assert len(list(csv.DictReader((out/'pieces.csv').open(encoding='utf-8-sig'))))==1890
    for name,(a,b,*_) in trials.items():
        print(name,[(p['step'],sum(len(v) for k,v in p['thighs'] if k.startswith('Knife_pleat')),len(dict(p['thighs']).get('Prayer_slip',[]))) for p in b['rows']])
if __name__=='__main__':build()
