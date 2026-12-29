"""Compare compression, shear and free cross-section rotation under identical supports."""
from hold218 import trial,room,digest,change
import json,html,os,time

options=[(c,s,w) for c,s in [(.1,.2),(.4,.4),(.7,.6),(1,.2),(.1,1)] for w in (0,.5,1)
         if (c,s,w)!=(.1,.2,0)]


def material(code,c,s,w):
    code=change(code,'links.push({a,b,len,gain:amount/(a.pin||b.pin?1:2)});',
        'const shear=r!==j&&c!==k?'+str(s)+':1;\n   links.push({a,b,len,compression:c!==k?'+str(c)+':1,gain:shear*amount/(a.pin||b.pin?1:2)});')
    return change(code,'   widthAxis.normalize();',
        '   widthAxis.normalize().lerp(targetSpan.copy(d).normalize(),'+str(1-w)+').normalize();')


def report(job,title,terminal):
    log=job/'progress.log'
    lines=log.read_text(encoding='utf8') if log.exists() else ''
    page='<!doctype html><meta charset="utf-8"><title>雨森布料測試</title>'
    if not terminal:page+='<meta http-equiv="refresh" content="10">'
    page+='<style>body{background:#14202b;color:white;font:16px/1.6 system-ui;max-width:1100px;margin:auto}pre{white-space:pre-wrap}img{width:24%}a{color:#adf}</style>'
    page+=f'<h1>雨森 · 採礦布料比較</h1><h2>{html.escape(title)}</h2><p>{time.strftime("%H:%M:%S")} · 共 {len(options)} 組，每組 61 步。畫面依序為敲擊、回彈、停頓與單袖。角度從垂直向下起算。所有測試共用相同動作，尚待目視確認。</p>'
    page+='<pre>'+html.escape(lines)+'</pre>'
    for i in range(len(options)):
        if not (job/str(i)/'ready.json').exists():continue
        page+=f'<h3><a href="{i}/hold.json">第 {i+1} 組</a></h3>'
        page+=''.join(f'<img src="{i}/{key}.jpg">' for key in ['18_0','24_0','60_0','60_2'])
    tmp=job/f'{os.getpid()}.tmp'
    tmp.write_text(page,encoding='utf8')
    tmp.replace(job/'status.html')


def sweep(job,event):
    if digest(room/'studio.js')!='d4810ea1bb3c97b6c2c3b541daf4251457a3ad1c6828d08a0093e86bad4c54a0':
        raise ValueError('Player drift')
    for i,opt in enumerate(options):
        event(f'{i+1}/{len(options)} · 壓縮、剪切、截面方向權重 {opt}')
        dest=job/str(i)
        r=trial(lambda code:material(code,*opt),dest)
        a,b=r['steps'][-1]['angle']
        angle=max(max(s['turn']) for s in r['steps'][18:])
        event(f"袖尖 {a:.1f}° / {b:.1f}°，最大回折 {angle:.1f}°，上翹 {r['peakRise']:.2f} mm，布長偏差 {r['maxLengthError']:.3f} mm，穿臂 {len(r['hitSteps'])} 步")
        (dest/'ready.json').write_text(json.dumps(opt))
    event('已清除暫存模型與逐幀原始資料，保留對照圖和量測。')
