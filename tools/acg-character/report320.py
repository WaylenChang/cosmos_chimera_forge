"""Three-way checks using the frozen 318 and 319 samples."""
import json,sys,hashlib,html
from PIL import Image
from resume_cut319 import collect,compare,ref,root,SETS
from survey320 import room
def report(names):
    old=collect(SETS)
    archived=root/('focus320_'+names[0])/'player.js'
    pin=hashlib.sha256((archived if archived.exists() else room/'studio.js').read_bytes()).hexdigest()
    ref.PINS[320]=(19121,pin)
    out=root/('focus320_'+names[0])
    page=['<meta charset=utf-8><style>body{background:#18202b;color:white;font:16px system-ui;margin:3%}img{max-width:100%}pre{line-height:1.6}</style><h1>雨森 318 / 319 / 320</h1><p>每步由左至右為 318、319、320。上半穿戴，下半紅裙。未採用。</p>']
    lines=[]
    for suffix in names:
        folder=root/('focus320_'+suffix)
        for name,c in ref.load(320,suffix).items():
            a,b,pa,pb,_=old[name]
            checks=list(compare(b,c))
            list(compare(a,c))
            number=c['id'].split(':')[1]
            sheet=Image.new('RGB',(864*len(checks),1152))
            lines.append(name+'  reverse / opposed / thigh / peak outer mm')
            for v,clip,path in zip([318,319,320],[a,b,c],[pa,pb,folder]):
                rows=clip['rows']
                lines.append(str(v)+' '+str([sum(ref.metrics(r)[j] for r in rows) for j in range(3)])+' '+str(round(max(r['extension']['Over skirt'] for r in rows),5)))
                import base64,io
                dressed=Image.open(path/(number+'.jpg'))
                for i,r in enumerate(rows):
                    for j,im in enumerate([dressed,Image.open(io.BytesIO(base64.b64decode(r['extra']['iso'])))]):
                        sheet.paste(im.crop((288*i,864,288*(i+1),1440)),(864*i+288*(v-318),576*j))
            import math,statistics
            for version,clip in enumerate([a,b,c],318):
                for part in ['Red skirt','Over skirt']:
                    pieces=[(r['extra'][k],q['extra'][k]) for r,q in zip(clip['rows'],a['rows'],strict=True) for k in r['pieces'] if r['extra'][k]['part']==part]
                    pin_mm=max(1000*math.dist(x,y) for p,q in pieces for x,y in zip(p['anchor'],q['anchor'],strict=True))
                    height=[1000*statistics.mean(x[1]-y[1] for x,y in zip(p['hem'],q['hem'],strict=True)) for p,q in pieces]
                    edge=max(abs(p.get('slide',0)) for p,q in pieces)
                    lines.append(f'{version} {part} mm pin vs 318 {pin_mm:.4f} edge error {edge:.3f} hem vs 318 {min(height):.2f}..{max(height):.2f}')
            for x,y,lost,new in checks:
                for layer in ['Red skirt','Over skirt']:
                    keys=[k for k in y['pieces'] if y['extra'][k]['part']==layer]
                    peaks=[max((abs(y['pieces'][k][j])-abs(x['pieces'][k][j]),k) for k in keys) for j in [0,1,2,3,6]]
                    lines.append(f"{y['step']} {layer} max increases vs 319 warp/inner/width/inner/gauge "+str([(round(delta,6),k) for delta,k in peaks]))
                lines.append(str(y['step'])+' '+str(ref.metrics(x)[:3])+' -> '+str(ref.metrics(y)[:3])+f' lost/new {lost}/{new} '+str([(k,len(f)) for k,f in y['thighs'] if f]))
                for j in [4,5]:
                    worse=sorted([(p[j]-x['pieces'][k][j],k) for k,p in y['pieces'].items() if p[j]>x['pieces'][k][j]],reverse=True)
                    lines.append(['reverse','opposed'][j-4]+' increases '+str(worse))
            sheet.save(out/(name+'.png'))
            page.append(f'<h2>{name}</h2><a href="{name}.png"><img src="{name}.png"></a>')
            print('\n'.join(lines))
            page.append('<pre>'+html.escape('\n'.join(lines))+'</pre>')
            lines.clear()
    (out/'index.html').write_text(''.join(page)+pin,encoding='utf8')
if __name__=='__main__':report(sys.argv[1:])
