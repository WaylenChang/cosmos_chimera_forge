"""Compare matching skins, cuts and default outfit. No automated visibility verdict."""
import json
from survey323 import root,audit,ports,base
out=root/'review323abc'
page=['<meta charset=utf-8><style>body{background:#18212b;color:#eee;font:16px system-ui;margin:3%}section{display:flex;overflow:auto;gap:12px}article{flex:1;min-width:340px}img{width:100%}pre{white-space:pre-wrap}</style><h1>雨森 322 / 323　慢蹲</h1><p>每欄為第 39、40、41 步。先看穿戴全身，再看正面和側面近景。接觸數不代表玩家看得到。</p><section>']
def read(folder):
    clip,=json.loads((folder/'result.json').read_bytes())
    return clip
control=root/'focus322_relative'
old=read(control)
for k in ['322','A','B','C']:
    folder=control if k=='322' else root/('focus323_'+k+'squat')
    if not (folder/'timing.json').exists():continue
    clip=read(folder)
    lines=[str(round(json.loads((folder/'timing.json').read_bytes())['seconds'],1))+' s']
    if k!='322':
        served=json.loads((folder/'served.json').read_bytes())
        if served['studio.js']!=base.source.digest(root/('rain82cloth'+k+'323')/'studio.js') or served[audit.MODEL]!=audit.GLB:raise ValueError(k)
        cuts=clip['rows'][0]['cut']
        for part in ['Red skirt','Over skirt']:
            group=[cuts[name] for name,v in old['rows'][0]['extra'].items() if name.startswith('Knife') and v['part']==part]
            if len(group)!=sum(v['part']==part for name,v in old['rows'][0]['extra'].items() if name.startswith('Knife')):raise ValueError((part,len(group)))
            def gain(i):
                return round(100*(sum(x['after'][i] for x in group)/sum(x['before'][i] for x in group)-1),2)
            lines.append(f'{part} 布面 {gain(0)}%　下襬 {gain(1)}%')
    for a,b,lost,new in audit.compare(old,clip):
        audit.check_history(b['slip'])
        gain,drop=audit.compression(a,b,'Over skirt')
        lines.append(f"{b['step']} 外裙展開 {gain} mm　下移 {drop} mm\n反轉／反向／大腿 {audit.ref.metrics(b)[:3]} 新增 {new} 減少 {lost}")
    page.append(f'<article><h2>{k}</h2><img src="../{folder.name}/111.jpg"><pre>'+chr(10).join(lines)+'</pre></article>')
(out/'index.html').write_text(''.join(page)+'</section>',encoding='utf8')
