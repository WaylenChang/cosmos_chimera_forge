"""Launch and supervise a paired screen and uninterrupted gait replay."""
import os,sys,subprocess,time,ctypes,html,json,traceback,shutil
from datetime import datetime
from pathlib import Path
import numpy as np
from check_collar77 import BASE,ROLES

name=sys.argv[1]
assert name.isalnum() and name.startswith('fit80')
root=BASE/name
jobs=[('review','verify.cjs',30),('motion','continuous.cjs',12)]
log=root/'run.log'

def records(folder):
    path=root/folder/'rows.jsonl'
    if not path.exists():return []
    return [json.loads(l) for l in path.read_bytes().splitlines(True) if l.endswith(b'\n')]

def publish(state,detail='',active=True):
    page=['<!doctype html><meta charset=utf-8><title>背帶與衣物檢查</title>']
    if active:page.append('<meta http-equiv="refresh" content="8">')
    page.append('<style>body{margin:3em auto;max-width:1050px;font:16px system-ui;color:#182f39;background:#f6f6f2}td,th{padding:6px 12px;border-bottom:1px solid #cad5d6;text-align:right}pre{white-space:pre-wrap}</style>')
    page.append(f'<h1>{name}　{state}</h1><p>{datetime.now():%Y-%m-%d %H:%M:%S}　<a href="run.log">執行紀錄</a>　<a href="../fit78seat1/review.html">無背帶對照</a></p>')
    if (root/'verified.txt').exists():page.append('<a href="review.html">背帶對照與穿插紀錄</a>')
    page.append('<p>相交取樣為背帶或肩墊與受測布料相交。兩側間距為無符號最近距離，不能單靠間距判定穿插。步距為胸部座標下相鄰幀的最大背帶頂點位移。完成僅代表檢查結束。</p>')
    for (folder,_,n),title in zip(jobs,['背包切換與動作取樣','走跑逐幀檢查 · 30 Hz']):
        rows=records(folder)
        page.append(f'<h2>{title}　{len(rows)} / {n}</h2><table><tr><th>角色</th><th>配色</th><th>動作</th><th>相交取樣</th><th>相交三角形對</th><th>邊距 P95 mm</th><th>衣物位移 mm</th><th>步距 mm</th></tr>')
        for r in rows:
            fit=r['fit']
            e=[d for f in fit for band in f['contact'] for row in band for d in row[1:3]]
            peak='—'
            if folder=='motion':
                a=np.array([f['tracks'] for f in fit])
                peak=round(np.linalg.norm(np.diff(a,axis=0),axis=-1).max(),1)
            drift=max(f['drift'] for f in fit) if folder=='review' else '—'
            fields=(r['role'],r['style'],r['clip'],f"{sum(bool(f['results']) for f in fit)} / {len(fit)}",
                    sum(v[0] for f in fit for v in f['results'].values()),round(np.percentile(e,95),1),drift,peak)
            page.append('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in fields)+'</tr>')
        page.append('</table>')
    if log.exists():detail+='\n'+'\n'.join(log.read_text(encoding='utf8',errors='replace').splitlines()[-6:])
    page.append('<pre>'+html.escape(detail)+'</pre>')
    tmp=root/'status.tmp'
    tmp.write_text(''.join(page),encoding='utf8')
    tmp.replace(root/'status.html')

def alert(msg,probe=False):
    (root/('alert-test.log' if probe else 'failure.log')).write_text(msg,encoding='utf8')
    if not probe:
        ctypes.windll.user32.MessageBoxW(None,msg[-700:],name+' 背帶檢查中斷',0x10010)

def worker():
    env=os.environ.copy()
    env.pop('QUICK',None)
    env['FPS']='30'
    for folder,script,n in jobs:
        env['OUT']=folder
        subprocess.run([shutil.which('node'),str(root/script),'detail',*ROLES],env=env,check=True)
        rows=records(folder)
        if len(rows)!=n:raise RuntimeError(folder+' incomplete')
        if folder=='review':
            from check_fit80 import check
            check(name)
            (root/'verified.txt').write_text('Paired screen complete')
        else:
            if (root/'motion/served.json').read_bytes()!=(root/'review/served.json').read_bytes():
                raise RuntimeError('Served assets changed')
            keys=set()
            for r in rows:
                keys.add((r['role'],r['style'],r['index']))
                if r['remount'] or len(r['fit'])!=r['steps']+1 or any(len(f['contact'])!=2 for f in r['fit']):
                    raise RuntimeError(r['key']+' replay mismatch')
            if len(keys)!=n:raise RuntimeError('Duplicate gait')
    (root/'complete.txt').write_text('Capture and verification completed')

def supervise():
    with log.open('x',encoding='utf8') as stream:
        proc=subprocess.Popen([sys.executable,'-u','-B',__file__,name,'worker'],stdout=stream,stderr=subprocess.STDOUT)
        (root/'worker.pid').write_text(str(proc.pid))
        last=None
        while proc.poll() is None:
            size=log.stat().st_size
            if size!=last:last=size;progress=time.monotonic()
            if time.monotonic()-progress>420:raise RuntimeError('No progress for 7 minutes. Inspect live worker before retry.')
            publish('檢查中')
            time.sleep(8)
        if proc.returncode or not (root/'complete.txt').exists():raise RuntimeError('Worker exited '+str(proc.returncode))
        publish('檢查完成',active=False)

if __name__=='__main__':
    if sys.argv[2]=='test':
        alert('Probe only',True)
        assert ctypes.windll.user32.MessageBoxW and (root/'alert-test.log').exists()
        publish('準備中')
        print('Status and alert probe OK')
    elif sys.argv[2]=='worker':worker()
    else:
        try:supervise()
        except BaseException:
            msg=traceback.format_exc()
            try:publish('檢查中斷',msg,False)
            finally:alert(msg)
            raise
