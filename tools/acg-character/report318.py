"""Compare final skinned material stations and matched contact triangles."""
import base64,csv,io,math,statistics,sys
from PIL import Image
from check318 import player,read,control,room,ref,source
import json
def report(suffixes):
    base=control()
    extra=read(317,'reference2')|read(317,'reference_rest')
    target=room.parent/('focus318_'+suffixes[0])
    trial={}
    digest=source.digest(player(suffixes[0]))
    folder={}
    for suffix in suffixes:
        path=room.parent/('focus318_'+suffix)
        assert json.loads((path/'served.json').read_bytes())['studio.js']==digest
        clips=read(318,suffix)
        for k in clips:
            assert k not in trial
            folder[k]=path
        trial.update(clips)
    assert trial.keys()==base.keys()
    page=['''<!doctype html><meta charset=utf-8><title>雨森 318</title><style>
    body{background:#141921;color:#edf4fc;font:16px system-ui;max-width:1220px;margin:auto;padding:24px}
    table{border-collapse:collapse;width:100%}td,th{padding:8px;text-align:right;border-bottom:1px solid #435065}
    b{color:#ffac91}em,a{color:#77ddce;font-style:normal}img{width:100%}h2{margin-top:48px}small{color:#afc0d3}</style>
    <h1>雨森 317 → 318</h1><p>局部回歸 · 原裝穿戴 · 30 Hz · 未採用</p>
    <a href="pieces.csv">裁片與接縫</a>　<a href="faces.csv">穿腿位置增減</a>　<a href="details.json">完整量測</a>
    <p>接縫以頂列相鄰裁片邊距減去原裁片邊距估算。裙襬滑移量採同一方式。腰點記錄與 317 的位置差。單位 mm。</p>''']
    pieces=[['action','step','piece','version','warp','liningWarp','width','liningWidth','reverse','opposed','gauge','extension','compression','waistGapDelta','hemGapDelta','hemChord','pinVs317','hemVs317','hits','lost','new']]
    faces=[['action','step','piece','leg','triangle','delta']]
    data={}
    def pair(a,b):
        return f'<td><{("b" if b>a else "em")}>{a} → {b}</{("b" if b>a else "em")}></td>' if a!=b else f'<td>{a}</td>'
    for name,c in trial.items():
        i=c['id'].split(':')[1]
        a=room.parent/('focus317_'+('low' if name in ('chr_pet_s','chr_defeated') else 'bend'))
        page.append(f'<h2>{name}</h2><table><tr><th>步</th><th>翻面</th><th>反向</th><th>穿腿</th><th>消失</th><th>新增</th><th>外裙伸長 mm</th><th>fit ms</th></tr>')
        data[name]=[]
        n=len(c['rows'])
        sheet=Image.new('RGB',(n*288,288*8))
        for h,path in enumerate((a,folder[name])):
            im=Image.open(path/(i+'.jpg'))
            sheet.paste(im.crop((0,864,im.width,1440)),(0,h*576))
        for col,(x,y,z) in enumerate(zip(base[name]['rows'],c['rows'],extra[name]['rows'],strict=True)):
            step=x['step']
            assert step==y['step']==z['step'] and x['pieces']==z['pieces'] and ref.contacts(x)==ref.contacts(z)
            old,new=ref.contacts(x),ref.contacts(y)
            lost,added=old-new,new-old
            for sign,hits in ((1,added),(-1,lost)):
                for (key,leg,f),count in hits.items():faces.append([name,step,key,leg,f,sign*count])
            page.append(f'<tr><td>{step}</td>'+''.join(pair(u,v) for u,v in zip(ref.metrics(x)[:3],ref.metrics(y)[:3]))+f'<td>{lost.total()}</td><td>{added.total()}</td>'+pair(*[round(r['extension']['Over skirt'],4) for r in [x,y]])+pair(round(x['fitMs']),round(y['fitMs']))+'</tr>')
            for h,r in enumerate((z,y)):
                im=Image.open(io.BytesIO(base64.b64decode(r['extra'].pop('iso'))))
                sheet.paste(im.crop((288*col,864,288*(col+1),1440)),(288*col,1152+h*576))
                for key,p in r['pieces'].items():
                    e=r['extra'][key]
                    def dist(k):return 1000*max(math.dist(u,v) for u,v in zip(e[k],z['extra'][key][k]))
                    def count(hits):return sum(v for k,v in hits.items() if k[0]==key)
                    pieces.append([name,step,key,317+h,*p,e['extension'],e['compression'],e.get('join'),e.get('slide'),e['opening'],dist('anchor'),dist('hem'),count((old,new)[h]),count(lost)*h,count(added)*h])
            data[name].append([z,y])
        sheet.save(target/(i+'.png'))
        page.append(f'</table><p>每欄依上表步序。每組正面、側面各一列。由上至下為穿戴 317、318，紅裙隔離 317、318。身體沿用原遮罩。</p><img src="{i}.png"><p><a href="../{a.name}/{i}.jpg">317 全景</a>　<a href="../{folder[name].name}/{i}.jpg">318 全景</a></p>')
    for k,v in [('pieces',pieces),('faces',faces)]:
        with (target/(k+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:csv.writer(f).writerows(v)
    (target/'details.json').write_text(json.dumps(data))
    (target/'review.html').write_text(''.join(page),encoding='utf8')
    import contextlib
    log=io.StringIO()
    with contextlib.redirect_stdout(log):ref.audit(base,trial)
    (target/'audit.txt').write_text(log.getvalue().replace('316 -> 317','317 -> 318'))
    print((target/'audit.txt').read_text())
if __name__=='__main__':report(sys.argv[1:])
