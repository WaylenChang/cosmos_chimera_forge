"""Compare final skinned 321 samples with the same 320 history."""
import base64,hashlib,html,io,json,math,statistics,sys
from PIL import Image
from resume_cut319 import compare,ref,root
from resume_cut320 import PIN
from survey321 import room

def measure(x,y):
    for layer in ['Red skirt','Over skirt']:
        keys=[k for k in x['pieces'] if x['extra'][k]['part']==layer]
        changes=[]
        for k in keys:
            a,b=x['extra'][k],y['extra'][k]
            if a['anchor']!=b['anchor']:raise ValueError(('Pin drift',k))
            chord=lambda e:1000*statistics.mean(math.dist(u,v) for u,v in zip(e['hem'],e['anchor'],strict=True))
            height=1000*statistics.mean(u[1]-v[1] for u,v in zip(a['hem'],b['hem'],strict=True))
            changes.append((k,chord(a),chord(b),height,abs(a['slide']),abs(b['slide'])))
        moved=[(k,round(a,2),round(b,2),round(h,2)) for k,a,b,h,_,_ in changes if abs(b-a)>.001 or abs(h)>.001]
        compressed=sorted(changes,key=lambda t:t[1])[:5]
        gain=statistics.mean(t[2]-t[1] for t in compressed)
        drop=statistics.mean(t[3] for t in compressed)
        yield f'{layer} compressed five mean chord gain {gain:.3f} mm / drop {drop:.3f} mm'
        yield f'{layer} (piece, chord before/after, drop mm) {moved}'
        yield 'peak edge error mm %.3f -> %.3f, largest increase %s'%(*[max(t[j] for t in changes) for j in [4,5]],max((round(t[5]-t[4],3),t[0]) for t in changes))
        yield 'peak increases warp/inner/width/inner/gauge mm '+str([max((round(abs(y['pieces'][k][j])-abs(x['pieces'][k][j]),6),k) for k in keys) for j in [0,1,2,3,6]])

def report(names):
    ref.PINS[320]=(19121,PIN)
    old={k:(c,root/('focus320_'+suffix)) for suffix in ['pair','checks'] for k,c in ref.load(320,suffix).items()}
    out=root/('focus321_'+names[0])
    file=out/'player.js'
    pin=hashlib.sha256((file if file.exists() else room/'studio.js').read_bytes()).hexdigest()
    ref.PINS[321]=(19122,pin)
    page=['<meta charset=utf-8><style>body{background:#171d27;color:#f1f4fa;font:16px system-ui;margin:3%}img{max-width:100%}pre{white-space:pre-wrap;line-height:1.6}</style><h1>雨森 320 / 321</h1><p>每步左 320、右 321。上半穿戴，下半紅裙。腰線至裙襬直線距離僅代表展開程度。未採用。</p>']
    total=[[],[]]
    if names[0] in ('glide','coupled','support','spread'):
        page.append('<p>以下逐步選取 320 各層腰線至裙襬直線距離最短的五片，追蹤同一批裁片。正值表示展開或向下位移。鄰片邊距誤差不等於縫線開裂。姿勢採樣無法判斷連續動作是否自然。</p>')
    for suffix in names:
        path=root/('focus321_'+suffix)
        for name,c in ref.load(321,suffix).items():
            b,prev=old[name]
            pairs=list(compare(b,c))
            number=c['id'].split(':')[1]
            sheet=Image.new('RGB',(576*len(pairs),1152))
            lines=[name+' reverse / opposed / thigh / outer mm']
            for h,(clip,folder) in enumerate([(b,prev),(c,path)]):
                rows=clip['rows']
                total[h].extend(rows)
                lines.append(f'{320+h} '+str([sum(ref.metrics(r)[j] for r in rows) for j in range(3)])+' '+str(round(max(r['extension']['Over skirt'] for r in rows),5)))
                dressed=Image.open(folder/(number+'.jpg'))
                for i,r in enumerate(rows):
                    for j,im in enumerate([dressed,Image.open(io.BytesIO(base64.b64decode(r['extra']['iso'])))]):
                        sheet.paste(im.crop((288*i,864,288*(i+1),1440)),(576*i+288*h,576*j))
            for x,y,lost,new in pairs:
                worse=[(k,j,p[j]-x['pieces'][k][j]) for k,p in y['pieces'].items() for j in [4,5] if p[j]>x['pieces'][k][j]]
                lines.append(f"{y['step']} {ref.metrics(x)[:3]} -> {ref.metrics(y)[:3]} lost/new {lost}/{new} worse {worse}")
                lines.extend(measure(x,y))
            if name!='chr_pet_s':
                sheet.resize((1152,384)).save(out/(name+'_preview.jpg'),quality=95)
            if name=='chr_pet_s':
                # Compare the isolated front at identical pixel coordinates.
                detail=Image.new('RGB',(576*len(pairs),280))
                for i in range(2*len(pairs)):
                    detail.paste(sheet.crop((288*i+72,646,288*i+216,786)).resize((288,280)),(288*i,0))
                detail.save(out/'red.png')
                page.append('<h2>慢蹲紅裙局部 · 39 / 40 / 41</h2><img src="red.png">')
            sheet.save(out/(name+'.png'))
            page.append(f'<h2>{name}</h2><a href="{name}.png"><img src="{name}.png"></a><pre>'+html.escape('\n'.join(lines))+'</pre>')
            print('\n'.join(lines))
    totals=[[sum(ref.metrics(r)[j] for r in rows) for j in range(3)] for rows in total]
    print(totals)
    (out/'index.html').write_text(''.join(page)+str(totals)+' '+pin,encoding='utf8')
if __name__=='__main__':report(sys.argv[1:])
