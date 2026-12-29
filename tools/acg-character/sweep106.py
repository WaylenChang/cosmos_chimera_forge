"""Build and compare live-only Amemori player variants in a dedicated Chrome."""
import base64
import contextlib
import hashlib
import html
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time
import traceback
from urllib.request import urlopen

from wasm105 import BASE,DST as CONTROL,HERE,ROLES
from verify_fixed96 import OLD,check_inputs,read,replay,require,verify
from sustain105 import run,report,score
import wasm97

# Width only changes the bounding hierarchy. The same ordered triangle
# predicates and constraint operations still run at the leaves.
PLANS={106:(8,False),107:(16,True),108:(32,True),109:(8,True)}
SIGNATURE='ba74380e703834f28aea0e003c21b5fcc6fa2a95e483837c785d33e2be74acca'


def compile_wasm(folder,src,mb,exports,simd):
    args=['--no-entry','--import-memory','--shared-memory',f'--initial-memory={mb<<20}',f'--max-memory={mb<<20}']
    args.extend('--export='+e for e in exports.split())
    out=folder/(src.stem+'.wasm')
    subprocess.run([BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-ffp-contract=off','-matomics','-mbulk-memory',
                    *(['-msimd128'] if simd else []),'-Wl,'+','.join(args),'-o',out,src],check=True)
    return base64.b64encode(out.read_bytes()).decode()


def build(version):
    width,simd=PLANS[version]
    folder=BASE/f'rain82perf{version}'
    src=(CONTROL/'studio.js').read_bytes()
    require(hashlib.sha256(src).hexdigest()==SIGNATURE,'105 control drift')
    text=src.decode()
    require('preview100' not in text,'Live only')
    folder.mkdir()
    for role in ROLES:
        f=role+'.glb'
        shutil.copyfile(CONTROL/f,folder/f)
        require((CONTROL/f).read_bytes()==(folder/f).read_bytes(),f)
    for f in ('physics97','pack99','hierarchy101','chest102','chest104','batch98','batch101'):
        shutil.copyfile(HERE/(f+'.c'),folder/(f+'.c'))
    hierarchy=folder/'hierarchy101.c'
    code=hierarchy.read_text().replace('(n+15)/16',f'(n+{width-1})/{width}').replace('l*16;',f'l*{width};').replace('p->first+16',f'p->first+{width}')
    hierarchy.write_text(code)
    kernel=folder/'physics97.c'
    code=kernel.read_text()
    # Reject only strictly exterior, exactly parallel X rays. Do not cull
    # equality or uncertain slab cases on the remaining two axes.
    key=' Box *p=boxes+i;\n V a=sub(p->lo,origin)'
    require(code.count(key)==1,'Unexpected hierarchy')
    kernel.write_text(code.replace(key,''' Box *p=boxes+i;
 if(dir.x==0 && (origin.x<p->lo.x || origin.x>p->hi.x)
    && dir.y!=0 && dir.z!=0 && abs(dir.y)>1e-300 && abs(dir.z)>1e-300)return d;
 V a=sub(p->lo,origin)'''))
    for tag,file,mb,exports in (
        ('window.chest102=(()=>','chest104',96,'__stack_pointer project102 refit101 bind102 query raster field104'),
        ('window.batch98=(()=>','batch101',32,'__stack_pointer dispatch strain relax101')):
        encoded=compile_wasm(folder,folder/(file+'.c'),mb,exports,simd)
        i=text.index("atob('",text.index(tag))+6
        text=text[:i]+encoded+text[text.index("'",i):]
    port=18801+version
    (folder/'studio.js').write_bytes(text.encode())
    (folder/'stage.json').write_text(json.dumps(dict(port=port,width=width,simd=simd)))
    (folder/'verify.cjs').write_bytes((CONTROL/'verify.cjs').read_bytes().replace(b'18906/',f'{port}/'.encode()))
    subprocess.run(['node','--check',folder/'studio.js'],check=True)
    return folder


@contextlib.contextmanager
def host(folder):
    original=wasm97.room
    ready=threading.Event()
    holder=[]
    def capture(path):
        server=original(path)
        holder.append(server)
        ready.set()
        return server
    wasm97.DST=folder
    wasm97.room=capture
    thread=threading.Thread(target=wasm97.serve,daemon=True)
    thread.start()
    require(ready.wait(15),'Room did not start')
    wasm97.room=original
    try:
        port=read(folder,'stage')['port']
        with urlopen(f'http://127.0.0.1:{port}/studio.js',timeout=10) as r:
            require(r.read()==(folder/'studio.js').read_bytes() and r.headers.get('Cross-Origin-Opener-Policy')=='same-origin','Room mismatch')
        yield
    finally:
        holder[0].shutdown()
        holder[0].server_close()
        thread.join(5)


def status(root,state,detail):
    line=time.strftime('%H:%M:%S')+' '+state+' '+detail
    print(line,flush=True)
    events=root/'events.log'
    with events.open('a',encoding='utf8') as f:
        f.write(line+'\n')
    refresh='<meta http-equiv="refresh" content="8">' if state in ('RUNNING','START') else ''
    page=f"""<!doctype html><meta charset="utf-8">{refresh}
    <title>Amemori live solver</title><style>body{{font:16px system-ui;background:#101d2a;color:#e2eff4;margin:4vw}}
    pre{{line-height:1.6;white-space:pre-wrap}}h2{{color:#79e6ce}}</style>
    <h1>Amemori · live physics</h1><h2>{html.escape(line)}</h2>
    <p>30 completed renders/s · 30 fixed steps/s · 1× · no growing debt</p>
    <p>Each candidate runs three deterministic replays and two 20-second live measurements against 99 in reversed order. All tests use the mounted outfit. No preview buffers.</p>
    <pre>{html.escape(events.read_text(encoding='utf8'))}</pre><a style="color:#abc" href="worker.log">Worker log</a>"""
    tmp=root/'page.tmp'
    tmp.write_text(page,encoding='utf8')
    tmp.replace(root/'index.html')


def metrics(version,name,ref):
    run(version,name)
    require(report(version,name)==ref,'Model mismatch')
    marks=read(BASE/f'rain82perf{version}'/name,'timing')['marks']
    return score(version,marks)


def worker(root):
    accepted=[]
    results={}
    for v in PLANS:
        status(root,'RUNNING',f'{v} building')
        folder=build(v)
        with host(folder):
            status(root,'RUNNING',f'{v} parity 10 / 30 / 60 Hz')
            replay(folder,'parity')
            try:
                ref=verify(OLD/'ref96',folder/'parity')
                require(ref==check_inputs(CONTROL/'check105a'),'Control mismatch')
                for rate in ('10','30','60'):
                    a,b=(read(p,rate) for p in (CONTROL/'check105a',folder/'parity'))
                    require(a['snapshots']==b['snapshots'] and a['images']==b['images'],'105 drift')
            except ValueError as exc:
                status(root,'RUNNING',f'{v} rejected: {exc}')
                continue
            status(root,'RUNNING',f'{v} matched 103 states and 54 PNGs')
            trials=[]
            for j,version in enumerate((99,v,v,99)):
                label=f'sweep{v}_{j}'
                status(root,'RUNNING',f'{v} trial {j+1}/4 · room {version}')
                m=metrics(version,label,ref)
                trials.append(m)
                status(root,'RUNNING',f'{version} · {m["fps"]:.2f} FPS · {m["speed"]:.3f}× · debt change {m["debt"]:+.3f} s')
            results[v]=trials
            (root/'results.json').write_text(json.dumps(results,indent=2))
            if all(m['passed'] for m in trials[1:3]):
                accepted.append(v)
                break
    if accepted:
        status(root,'PASSED',f'Room {accepted[0]} met both live gates and parity')
    else:
        best=max(results,key=lambda k:min(t['fps'] for t in results[k][1:3]),default=None)
        status(root,'BELOW_TARGET',f'No candidate passed both gates. Best minimum throughput room {best}.')


def notify(root,message):
    (root/'alert.txt').write_text(message,encoding='utf8')
    # A timed desktop notification prevents a failed job from waiting for input.
    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-WindowStyle','Hidden','-Command',
        "$s=New-Object -ComObject WScript.Shell; $s.Popup($env:RAIN_MESSAGE,45,'Amemori live physics',48)"],
        env={**os.environ,'RAIN_MESSAGE':message+'\n'+str(root/'index.html')},timeout=60)


def watch(root):
    status(root,'START','Watchdog active')
    with (root/'worker.log').open('w',encoding='utf8') as log:
        p=subprocess.Popen([sys.executable,'-B','-u',__file__,'worker',str(root)],stdout=log,stderr=log,
                           env={**os.environ,'PYTHONIOENCODING':'utf-8'})
        (root/'pids.json').write_text(json.dumps(dict(worker=p.pid,watchdog=os.getpid())))
        warned=False
        while p.poll() is None:
            if not warned and time.time()-(root/'events.log').stat().st_mtime>600:
                warned=True
                notify(root,'No progress for 10 minutes. Check the worker before restarting.')
            time.sleep(3)
    last=(root/'events.log').read_text(encoding='utf8').splitlines()[-1]
    if p.returncode or not any(x in last for x in (' PASSED ',' BELOW_TARGET ')):
        status(root,'FAILED',f'Worker stopped with code {p.returncode}. See worker log.')
        notify(root,'Live solver evaluation failed or was interrupted.')
    elif ' BELOW_TARGET ' in last:
        notify(root,last)


if __name__=='__main__':
    mode=sys.argv[1]
    root=Path(sys.argv[2]).resolve()
    if mode=='serve':
        require(root.parent==BASE.resolve() and root.name in {f'rain82perf{v}' for v in PLANS},'Invalid room')
        wasm97.DST=root
        wasm97.serve()
    elif mode=='watch':
        root.mkdir()
        try:
            watch(root)
        except Exception:
            traceback.print_exc()
            notify(root,'Solver watchdog failed.')
            raise
    elif mode=='worker':
        worker(root)
    else:
        raise ValueError(mode)
