"""Compare the stabilized solver against 173 including the new common clock."""
from cloth175 import room,base
from cloth173 import room as prior
from review173 import build
from review167 import load
from paired166 import paired
from faces173 import verified
import json


def baseline(room=room,prior=prior,*,label="vs173",lower="lower_clock"):
    paired(prior/'faces',room/'faces')
    old,new=[load(d/'faces','result.json') for d in [prior,room]]
    differences=[]
    for a,b in zip(old,new,strict=True):
        for i,(x,y) in enumerate(zip(a['rows'],b['rows'],strict=True)):
            if x['bottoms'].keys()!=y['bottoms'].keys():
                raise ValueError('Missing bottom piece')
            for name,(length,gap,n) in y['bottoms'].items():
                if n!=x['bottoms'][name][2] or length>.01 or gap>.001:
                    raise ValueError((name,length,gap,n))
            if x['bottoms']!=y['bottoms']:
                differences.append([b['name'],i,x['bottoms'],y['bottoms']])
    print('Lower garment measurement changes',len(differences))
    (room/'faces'/(lower+'.json')).write_text(json.dumps(differences))
    a,b=verified(prior),verified(room)
    result={}
    for name in ['opposed','thin','reversed','areaPct']:
        before=[abs(a[k][name]) for k in a]
        after=[abs(b[k][name]) for k in a]
        worse=[(k,abs(b[k][name])-abs(a[k][name])) for k in a if abs(b[k][name])>abs(a[k][name])+1e-6]
        worse.sort(key=lambda r:-r[1])
        combine=max if name=='areaPct' else sum
        result[name]=dict(before=combine(before),after=combine(after),worse=worse)
        print(name,combine(before),combine(after),len(worse),worse[:2])
    (room/'faces'/(label+'.json')).write_text(json.dumps(result,indent=2))
    return result


if __name__=='__main__':
    build(room,base,prior)
    (room/'faces/contact_vs174.json').write_bytes((room/'faces/paired.json').read_bytes())
    delta=baseline()
    page=room/'review.html'
    html=page.read_text(encoding='utf8')
    table='<h2>修正時間步進前後 · 78 個姿勢</h2><table><tr><th>指標</th><th>173</th><th>175</th><th>惡化片次</th></tr>'
    for key,label in [('opposed','內外層朝向相反'),('thin','投影厚度不足一半'),('reversed','內襯投影反向'),('areaPct','最大面積偏差 %')]:
        r=delta[key]
        table+=f"""<tr><td>{label}</td><td>{round(r['before'],2)}</td><td>{round(r['after'],2)}</td><td>{len(r['worse'])}</td></tr>"""
    table+='</table><p><a href="faces/vs173.json">逐片退步紀錄</a>　<a href="faces/lower_clock.json">裙擺與腰繩時間步進差異</a></p>'
    page.write_text(html.replace('<article>',table+'<article>',1),encoding='utf8')
