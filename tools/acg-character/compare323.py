"""Matched default outfit views with per-piece contact deltas."""
import json,html
from checks323 import root,out,audit,base
def load(folder):
    return {c['name']:(folder,c) for c in json.loads((folder/'result.json').read_bytes())}
def report():
    groups={'322':load(root/'focus322_checks')}
    for k in ['322','C','A','B']:
        version='322' if k=='322' else '323'
        f=root/('focus'+version+'_'+k+'checks323')
        if not (f/'timing.json').exists():continue
        served=json.loads((f/'served.json').read_bytes())
        room=base.room if k=='322' else root/('rain82cloth'+k+'323')
        if served['studio.js']!=base.source.digest(room/'studio.js') or served[audit.MODEL]!=audit.GLB:raise ValueError(k)
        groups.setdefault(k,{}).update(load(f))
    page=['<meta charset=utf-8><style>body{background:#18212b;color:#eee;font:16px system-ui;margin:3%}section{display:flex;overflow:auto;gap:12px}article{flex:1;min-width:420px}img{width:100%}pre{white-space:pre-wrap}</style><h1>雨森 323　站姿與動作</h1><p>站姿取起始三步。穿戴正面、側面、斜後方與兩個近景。接觸與反向面須對照畫面，未確認遮蔽。</p>']
    for name,(folder,control) in groups['322'].items():
        page.append('<h2>'+name+'</h2><section>')
        for k,group in groups.items():
            if name not in group:continue
            f,c=group[name]
            num=c['id'].split(':')[1]
            lines=[]
            for a,b,lost,new in audit.compare(control,c):
                if name!='chr_idle':audit.check_history(b['slip'])
                worse=[key for key,p in b['pieces'].items() if any(p[i]>a['pieces'][key][i] for i in [4,5])]
                lines.append(f"{b['step']} 反轉／反向／大腿 {audit.ref.metrics(b)[:3]} 新增 {new} 減少 {lost} 接觸 {[x[0] for x in b['thighs']]} 反轉或反向增加 {worse}")
            page.append(f'<article><h3>{k}</h3><img src="../{f.name}/{num}.jpg"><pre>'+html.escape(chr(10).join(lines))+'</pre></article>')
        page.append('</section>')
    (out/'checks.html').write_text(''.join(page),encoding='utf8')
if __name__=='__main__':report()
