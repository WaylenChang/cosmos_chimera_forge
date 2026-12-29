"""Matched 323C / 324 diagnostics. Visibility requires dressed review."""
from survey324 import audit,root,out,ports,player,pin
import json,math,html
from statistics import mean
def load(folder,k):
    served=json.loads((folder/'served.json').read_bytes())
    audit.require(served['studio.js']==(pin if k=='C' else audit.digest(player(k).encode())) and served[audit.MODEL]==audit.GLB,folder)
    return {c['name']:(folder,c) for c in json.loads((folder/'result.json').read_bytes())}
def lateral(a,b,key):
    old=a['extra'][key]['hem']
    new=b['extra'][key]['hem']
    v=[x-y for x,y in zip(old[-1],old[0])]
    return 1000*sum(t*mean(q[j]-p[j] for p,q in zip(old,new)) for j,t in enumerate(v))/max(1e-9,math.hypot(*v))
def describe(control,clip):
    lines=[]
    for a,b,lost,new in audit.compare(control,clip):
        if clip['name']!='chr_idle':audit.check_history(b['slip'])
        keys=[key for key in a['pieces'] if a['extra'][key]['part']=='Over skirt']
        gain,drop=audit.compression(a,b,'Over skirt')
        moves=b.get('moves',[])
        seen=[(key,round(delta,3),round(field,3)) for key,delta,field in moves if key in keys]
        regress=[key for key,p in b['pieces'].items() if any(p[j]>a['pieces'][key][j] for j in (4,5))]
        worst=[]
        for j in (0,1,2,3,6):
            diff,key=max((p[j]-a['pieces'][key][j],key) for key,p in b['pieces'].items())
            if diff>1e-6:worst.append((audit.METRICS[j],key,round(diff,5)))
        lines.append(f"{b['step']}　展開 {gain}　下移 {drop}　橫移 {mean(abs(lateral(a,b,key)) for key in keys):.2f} mm\n反轉／反向／大腿 {audit.ref.metrics(b)[:3]}　新增 {new}　移除 {lost}　外裙最大拉伸 {b['extension']['Over skirt']:.3f} mm")
        lines.append('<details><summary>逐片差異</summary>'+html.escape(f"反轉或反向增加 {regress}\n最大誤差增量 {worst}\n接觸 {b['thighs']}\n外裙側滑（約束後、輸入絕對值 mm） {seen}")+'</details>')
    return '<br>'.join(lines)
def report():
    groups={'C':load(root/'focus323_Csquat','C')|load(root/'focus323_Cchecks323','C')}
    page=['<meta charset=utf-8><style>body{background:#18212b;color:#eee;font:16px system-ui;margin:3%}section{display:flex;overflow:auto;gap:10px}article{flex:1;min-width:360px}img{width:100%}div{overflow-wrap:anywhere;white-space:pre-wrap}summary{color:#8de;cursor:pointer}</style><h1>雨森 324　穿戴比較</h1><p>323C 對照　X 合併　F 增加蓬度　S 受壓側滑。每組結束後重新載入可見新結果。未採用。</p><p>展開與下移追蹤對照版腰襬直線最短的五片。橫移為外裙各片下襬相對 323C 沿原寬度方向的平均絕對位移，包含版型差異。接觸量無法判定遮蔽。</p>']
    for k in ports:
        groups[k]={}
        for tag in ['squat','checks']:
            f=root/('focus324_'+k+tag)
            if not (f/'timing.json').exists():continue
            groups[k].update(load(f,k))
            t=json.loads((f/'timing.json').read_bytes())
            page.append(f"<p>{k} {tag}　{t['seconds']:.1f} s　推進 {sum(a[3] for a in t['plan'])} 步　取樣 {sum(len(a[2]) for a in t['plan'])} 步</p>")
    for name,(_,control) in groups['C'].items():
        page.append('<h2>'+name+'</h2><section>')
        for k,clips in groups.items():
            if name not in clips:continue
            f,c=clips[name]
            number=c['id'].split(':')[1]
            page.append(f'<article><h3>{k}</h3><img src="../{f.name}/{number}.jpg"><div>'+describe(control,c)+'</div></article>')
        page.append('</section>')
    tmp=out/'report.tmp'
    tmp.write_text(''.join(page),encoding='utf8')
    tmp.replace(out/'index.html')
if __name__=='__main__':report()
