"""Compare 322 against the frozen 321 samples."""
import base64,hashlib,html,io,json,math,statistics,sys
from PIL import Image
from resume_cut319 import compare,ref,root
from survey322 import PIN
from survey322 import room

from report321 import measure

def report(names):
    ref.PINS[321]=(19122,PIN)
    old={k:(c,root/('focus321_'+suffix)) for suffix in ['spread','checks'] for k,c in ref.load(321,suffix).items()}
    out=root/('focus322_'+names[0])
    file=out/'player.js'
    pin=hashlib.sha256((file if file.exists() else room/'studio.js').read_bytes()).hexdigest()
    ref.PINS[322]=(19123,pin)
    page=['<meta charset=utf-8><style>body{background:#171d27;color:#f1f4fa;font:16px system-ui;margin:3%}img{max-width:100%}pre{white-space:pre-wrap;line-height:1.6}</style><h1>雨森 321 / 322</h1><p>每步左 321、右 322。上半穿戴，下半紅裙。腰線至裙襬直線距離僅代表展開程度。未採用。</p>']
    total=[[],[]]
    page.append('<p>每步的 active / mean slip mm / friction impulse 依序為接觸節點數、每個自由節點的平均累積相對滑移量（含衰減）、所有節點摩擦造成的速率變化量總和（m/s）。滑移量與最終裙襬位移分開計算。</p>')
    page.append('<p>以下逐步選取 321 各層腰線至裙襬直線距離最短的五片，追蹤同一批裁片。正值表示展開或向下位移。鄰片邊距誤差不等於縫線開裂。姿勢採樣無法判斷連續動作是否自然。</p>')
    for suffix in names:
        path=root/('focus322_'+suffix)
        for name,c in ref.load(322,suffix).items():
            b,prev=old[name]
            pairs=list(compare(b,c))
            number=c['id'].split(':')[1]
            sheet=Image.new('RGB',(576*len(pairs),1152))
            lines=[name+' reverse / opposed / thigh / outer mm']
            for h,(clip,folder) in enumerate([(b,prev),(c,path)]):
                rows=clip['rows']
                total[h].extend(rows)
                lines.append(f'{321+h} '+str([sum(ref.metrics(r)[j] for r in rows) for j in range(3)])+' '+str(round(max(r['extension']['Over skirt'] for r in rows),5)))
                dressed=Image.open(folder/(number+'.jpg'))
                for i,r in enumerate(rows):
                    for j,im in enumerate([dressed,Image.open(io.BytesIO(base64.b64decode(r['extra']['iso'])))]):
                        sheet.paste(im.crop((288*i,864,288*(i+1),1440)),(576*i+288*h,576*j))
            for x,y,lost,new in pairs:
                worse=[(k,j,p[j]-x['pieces'][k][j]) for k,p in y['pieces'].items() for j in [4,5] if p[j]>x['pieces'][k][j]]
                lines.append(f"{y['step']} {ref.metrics(x)[:3]} -> {ref.metrics(y)[:3]} lost/new {lost}/{new} worse {worse}")
                for red in [True,False]:
                    sub=[t for t in y['slip'] if t[0]==red]
                    if not sub or not all(math.isfinite(v) for t in sub for v in t):raise ValueError((name,y['step'],sub))
                    lines.append(('red' if red else 'over')+' active / mean slip mm / friction impulse '+str([(n,round(1000*u/288,3),round(j,3)) for _,n,u,j in sub]))
                if suffix=='velocity':
                    # Retain the rejected direct-grid trial with its exact pin drift.
                    shifts=[(1000*math.dist(u,v),k) for k in x['pieces'] for u,v in zip(x['extra'][k]['anchor'],y['extra'][k]['anchor'],strict=True)]
                    lines.append('REJECTED pin drift (mm, cut) '+str(max(shifts)))
                else:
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
