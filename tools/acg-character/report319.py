"""Compare the mounted 319 player with the original continuation318 captures."""
import base64,csv,io,json,math,statistics,sys
from PIL import Image
from check318 import ref,read
from survey319 import room,source
from resume_cut318 import PIN
root=room.parent
def collect(suffixes):
    if source.digest(root/'continuation318/studio.js')!=PIN:raise ValueError('Expected continuation318')
    folders={}
    for suffix in suffixes:
        path=root/('focus319_'+suffix)
        digest=source.digest(path/'player.js' if (path/'player.js').exists() else room/'studio.js')
        ref.PINS[319]=(19120,digest)
        for name,c in ref.load(319,suffix).items():
            if name in folders:raise ValueError('duplicate '+name)
            key={'chr_pet_s':'layers','chr_getup':'reach'}.get(name,'control')
            a=read(318,key)[name]
            assert (a['id'],a['advanced'],a['duration'])==(c['id'],c['advanced'],c['duration'])
            folders[name]=(a,c,root/('focus318_'+key),path,digest)
    if len({v[-1] for v in folders.values()})!=1:raise ValueError('mixed players')
    return folders
def report(suffixes):
    trials=collect(suffixes)
    out=root/('focus319_'+suffixes[0])
    page=['''<!DOCTYPE html><meta charset=utf-8><title>雨森 318 → 319</title><style>
    body{font:16px system-ui;background:#171c26;color:#edf1fa;max-width:1230px;margin:auto;padding:25px}
    h2{margin-top:42px}td,th{text-align:right;padding:7px 9px;border-bottom:1px solid #435061}
    table,img{width:100%}table{border-collapse:collapse}b{color:#ff9b87}a,em{color:#62dfc7;font-style:normal}
    </style><h1>雨森 318 → 319</h1><p>原裝穿戴 · 30 Hz · 逐步推進 · 未採用</p>
    <a href="pieces.csv">逐裁片</a>　<a href="faces.csv">穿腿三角形增減</a>　<a href="audit.txt">量測摘要</a>
    <p>每組左為 318，右為 319。上方為穿戴，下方為紅裙隔離。隔離沿用原身體遮罩，隱藏大腿表面另計入交叉。邊距變化以原裁片間距為基準，無法直接代表縫線開裂。時間為完整貼合與診斷。</p>''']
    lines=[]
    def log(*args):lines.append(' '.join(map(str,args)))
    def cell(a,b):
        tag='em' if b<a else 'b'
        return f'<td><{tag}>{a} → {b}</{tag}></td>' if a!=b else f'<td>{a}</td>'
    records=[['action','step','piece','part','version','hits','removed','added','warp','innerWarp','width','innerWidth','reverse','opposed','gauge','extension','compression','topGapDelta','hemGapDelta','hemChord','pinDiff','hemDiff','hemYDiff']]
    flags=[['action','step','piece','leg','triangle','change']]
    allpairs=[]
    def hits(r,k):return len(dict(r['thighs']).get(k,[]))
    def role(k,r):
        if k.startswith(('Pennant','Prayer_slip')):return k
        return r['extra'][k]['part']
    def part(r,layer):return sum(len(h) for k,h in r['thighs'] if role(k,r)==layer)
    for name,(a,b,old,new,digest) in trials.items():
        number=a['id'].split(':')[1]
        n=len(a['rows'])
        sheet=Image.new('RGB',(576*min(3,n),1152*math.ceil(n/3)))
        images=[Image.open(folder/(number+'.jpg')) for folder in [old,new]]
        page.append(f'<h2>{name}</h2><table><tr><th>步</th><th>穿腿</th><th>紅裙</th><th>018</th><th>翻面</th><th>反向</th><th>消失</th><th>新增</th><th>外裙伸長 mm</th><th>fit ms</th></tr>')
        pairs=list(zip(a['rows'],b['rows'],strict=True))
        allpairs.extend(pairs)
        for col,(x,y) in enumerate(pairs):
            step=x['step']
            assert (step,x['t'],x['pieces'].keys())==(y['step'],y['t'],y['pieces'].keys())
            u,v=ref.contacts(x),ref.contacts(y)
            for sign,h in ((-1,u-v),(1,v-u)):
                for (key,leg,f),count in h.items():flags.append([name,step,key,leg,f,sign*count])
            tag='Knife_pleat018'
            def scores(r):return [ref.metrics(r)[2],part(r,'Red skirt'),hits(r,tag),*ref.metrics(r)[:2]]
            page.append(f'<tr><td>{step}</td>'+''.join(cell(l,m) for l,m in zip(scores(x),scores(y)))+f'<td>{(u-v).total()}</td><td>{(v-u).total()}</td>'+cell(*[round(r['extension']['Over skirt'],4) for r in (x,y)])+cell(round(x['fitMs']),round(y['fitMs']))+'</tr>')
            log(name,step,'thigh red 018 reverse opposed',scores(x),'->',scores(y),'lost/new',(u-v).total(),(v-u).total(),'018 trace',y['trace'][tag])
            for h,r in enumerate([x,y]):
                for j,im in enumerate([images[h],Image.open(io.BytesIO(base64.b64decode(r['extra']['iso'])))]):
                    sheet.paste(im.crop((288*col,864,288*(col+1),1440)),(576*(col%3)+288*h,1152*(col//3)+j*576))
            for k in x['pieces']:
                for h,r in enumerate([x,y]):
                    e=r['extra'][k]
                    def diff(key):return max(1000*math.dist(l,m) for l,m in zip(e[key],x['extra'][k][key]))
                    dy=1000*statistics.mean(l[1]-m[1] for l,m in zip(e['hem'],x['extra'][k]['hem']))
                    records.append([name,step,k,role(k,r),318+h,hits(r,k),h*sum(i for t,i in (u-v).items() if t[0]==k),h*sum(i for t,i in (v-u).items() if t[0]==k),*r['pieces'][k],e['extension'],e['compression'],e.get('join',0),e.get('slide',0),e['opening'],diff('anchor'),diff('hem'),dy])
        sheet.save(out/(number+'.png'))
        sheet.thumbnail((960,1280));sheet.save(out/(number+'preview.jpg'),quality=93)
        page.append(f'</table><p>每排三組，依上表步序。<a href="../{old.name}/{number}.jpg">318 全景</a>　<a href="../{new.name}/{number}.jpg">319 全景</a></p><a href="{number}.png"><img src="{number}.png"></a>')
        log(name,'totals',[[sum(ref.metrics(p[h])[j] for p in pairs) for j in range(3)] for h in [0,1]])
    log('total reverse opposed thigh',[[sum(ref.metrics(p[h])[j] for p in allpairs) for j in range(3)] for h in [0,1]])
    log('lost added',*[sum((ref.contacts(p[h])-ref.contacts(p[1-h])).total() for p in allpairs) for h in [0,1]])
    log('median ms',*[round(statistics.median(p[h]['fitMs'] for p in allpairs)) for h in [0,1]])
    for layer in ['Red skirt','Over skirt','Apron','Prayer_slip','all']:
        items=[(a,b) for a,b in zip(records[1::2],records[2::2],strict=True) if layer=='all' or a[3]==layer]
        log(layer,'thigh',*[sum(p[h][5] for p in items) for h in [0,1]])
        for j in [8,9,14,15,16,17,18,20,21,22]:
            worst=max(items,key=lambda p:abs(p[1][j])-abs(p[0][j]))
            log(layer,records[0][j],*[round(max(abs(p[h][j]) for p in items),5) for h in (0,1)],'increase',round(abs(worst[1][j])-abs(worst[0][j]),5),*worst[1][:3])
    for k in ['hardware','trim','strap']:log(k,*[max(p[h]['extension'][k] for p in allpairs) for h in [0,1]])
    for j in [5,12,13]:
        gain=sorted([(b[j]-a[j],*a[:3]) for a,b in items if b[j]>a[j]],reverse=True)
        log(records[0][j],len(gain),gain[:6])
    log('newly hit',[(b[:3],b[5]) for a,b in items if b[5] and not a[5]])
    for file,data in [('pieces',records),('faces',flags)]:
        with (out/(file+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(data)
    (out/'index.html').write_text(''.join(page),encoding='utf8')
    (out/'audit.txt').write_text('\n'.join(lines),encoding='utf8')
    print('\n'.join(lines))
if __name__=='__main__':report(sys.argv[1:])
