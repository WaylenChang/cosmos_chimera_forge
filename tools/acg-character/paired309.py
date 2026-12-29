"""Bounded full-motion comparison on an isolated copy of the 307 player."""
from cloth307 import room,wasm97,digest,publish,change
from survey307 import inputs,verify
from survey294 import readings
from pathlib import Path
from tempfile import TemporaryDirectory
from html import escape
import os,sys,json,shutil,threading,subprocess,ctypes,time,traceback,psutil
here=Path(__file__).resolve().parent
job=room/'pairedFaces'
done=job/'complete.json'
failed=job/'failure.txt'
page=job/'status.html'
count=11


def candidate():
    verify()
    src=(room/'studio.js').read_text(encoding='utf8')
    marker=' function tighten307(s){'
    src=change(src,marker,(here/'face309.js').read_text()+marker)
    return change(src,'    tighten307(surface);','    face309(surface);\n    tighten307(surface);')


def baseline():
    with (room/'survey307/clips.jsonl').open('rb') as f:
        return [json.loads(next(f))[0] for _ in range(count)]


def compare(a,b):
    if (a['id'],a['name'],a['duration'])!=(b['id'],b['name'],b['duration']):raise ValueError('Clip mismatch')
    flags=[0]*4
    new=[]
    peak=[0.]*4
    for i,(old,row) in enumerate(zip(a['rows'],b['rows'],strict=True)):
        if old['t']!=row['t'] or row['hits']!=old['hits']:raise ValueError('Clock or sleeve contact changed')
        if old['strain']!=row['strain'] or old['assemblies']!=row['assemblies']:raise ValueError('Independent cloth changed')
        for part,x in readings(row):
            y=old['waist'][part]
            for j in (0,1):
                flags[2*j]+=y[4+j];flags[2*j+1]+=x[4+j]
                if x[4+j]>y[4+j]:new.append([i,part,j,x[4+j]-y[4+j]])
            for j in (0,1,2,3):peak[j]=max(peak[j],x[j]-y[j])
    if b['rows'][0]['t'] or abs(b['rows'][-1]['t']-b['duration'])>1e-7:raise ValueError('Incomplete motion')
    return dict(name=b['name'],poses=len(b['rows']),flags=flags,new=new,peakIncrease=peak)


def update(results,state,terminal=False):
    head='' if terminal else '<meta http-equiv="refresh" content="10">'
    out=[f'<!doctype html><meta charset="utf-8">{head}<title>雨森 · 內襯比較</title><style>body{{background:#101b2a;color:#e5ecf5;font:16px system-ui;margin:4vw}}td,th{{padding:10px;border-bottom:1px solid #456}}a{{color:#7de}}</style>',
         f'<h1>雨森 · 內襯比較　{len(results)} / {count}</h1><p>{escape(state)} · {time.strftime("%H:%M:%S")}</p>',
         '<p>使用 307 版前 11 個完整動作，逐步比較共用修正。數字為三角面次數，其他檢查與視覺驗收仍需分開確認。</p><p><a href="../actions.html">全動作進度</a></p>',
         '<table><tr><th>動作</th><th>姿勢</th><th>翻面（前 → 後）</th><th>對折（前 → 後）</th><th>新增異常紀錄</th><th>內襯長度誤差最大增量 mm</th></tr>']
    for r in results:
        a,b,c,d=r['flags']
        out.append(f'<tr><td>{escape(r["name"])}</td><td>{r["poses"]}</td><td>{a} → {b}</td><td>{c} → {d}</td><td>{len(r["new"])}</td><td>{r["peakIncrease"][1]:.4f}</td></tr>')
    tmp=job/f'{os.getpid()}.tmp'
    tmp.write_text(''.join(out)+'</table>',encoding='utf8');tmp.replace(page)


def guard(pid):
    parent=psutil.Process(pid)
    while not done.exists() and not failed.exists():
        if not parent.is_running() or time.time()-page.stat().st_mtime>120:raise RuntimeError('Paired review stopped')
        time.sleep(6)


def run(port=19209,indices=None):
    refs=baseline()
    results=[]
    update(results,'正在核對模型與量測程式')
    (job/'supervisor.pid').write_text(str(os.getpid()))
    (job/'alert-test.txt').write_text('Notification path self-test')
    watcher=subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),str(os.getpid())])
    (job/'watchdog.pid').write_text(str(watcher.pid))
    with TemporaryDirectory(dir=room.parent) as tmp:
        folder=Path(tmp)
        for f in ('weave.c','weave.wasm','coverage.js'):shutil.copyfile(room/f,folder/f)
        publish(room,folder,candidate(),19107,port)
        runner=(room/'coverage.cjs').read_text().replace('19107/',f'{port}/')
        runner=change(runner,"const count=await ev('asset.actualClips.size');",f"if(await ev('asset.actualClips.size')!==159)throw Error('Inventory changed');const count={count};")
        runner=change(runner,"fs.writeFileSync(process.env.OUT+'/result.json',JSON.stringify(rows));","")
        if indices is not None:
            probe=(folder/'coverage.js').read_text()
            probe=change(probe,'clips.slice(first,last)',f'{json.dumps(indices)}.map(i=>clips[i]).slice(first,last)')
            (folder/'coverage.js').write_text(probe)
        (folder/'coverage.cjs').write_text(runner)
        server=wasm97.room(folder)
        original=wasm97.BASE/'hang61fit63c'
        for p in [*original.glob('*.bin'),original/'original.json']:server.room_overrides['/'+p.name]=p
        class Isolated(server.RequestHandlerClass):
            def end_headers(self):
                self.send_header('Cross-Origin-Opener-Policy','same-origin')
                self.send_header('Cross-Origin-Embedder-Policy','require-corp')
                super().end_headers()
            def log_message(self,*args):pass
        server.RequestHandlerClass=Isolated
        host=threading.Thread(target=server.serve_forever,daemon=True);host.start()
        expected=inputs()
        expected['served.json']['studio.js']=digest(folder/'studio.js')
        out=folder/'data'
        try:
            with (job/'progress.log').open('w') as log:
                p=subprocess.Popen(['node','coverage.cjs','detail'],cwd=folder,env={**os.environ,'OUT':'data','CONTINUOUS':'1'},stdout=log,stderr=subprocess.STDOUT)
                (job/'worker.pid').write_text(str(p.pid))
                start=time.time()
                while True:
                    status=p.poll()
                    if watcher.poll() is not None:raise RuntimeError('Watchdog stopped')
                    raw=out/'clips.jsonl'
                    if raw.exists():
                        for name,data in expected.items():
                            if json.loads((out/name).read_bytes())!=data:raise ValueError('Input mismatch')
                        lines=raw.read_bytes().splitlines(keepends=True)
                        for l in lines[len(results):]:
                            if not l.endswith(b'\n'):break
                            c,=json.loads(l)
                            results.append(compare(refs[len(results)],c))
                            (job/'compared.json').write_text(json.dumps(results,indent=2))
                            start=time.time()
                    update(results,'逐幀比對中')
                    if status is not None:break
                    if time.time()-start>1260:raise RuntimeError('No motion completed within the worker timeout')
                    time.sleep(5)
                if status or len(results)!=count:raise RuntimeError('Incomplete comparison. See progress.log')
        finally:
            if 'p' in locals() and p.poll() is None:p.terminate();p.wait()
            server.shutdown();host.join();server.server_close()
    done.write_text(json.dumps(dict(inputs=expected,clips=len(results),poses=sum(x['poses'] for x in results))))
    update(results,'量測結束，待驗收',True)


if __name__=='__main__':
    options={}
    if os.environ.get('CLOTH_PAIR')=='slip310':
        from slip310 import job,page,baseline,candidate,compare,update,indices
        count=len(indices)
        done=job/'complete.json'
        failed=job/'failure.txt'
        options=dict(port=19210,indices=indices)
    elif os.environ.get('CLOTH_PAIR')=='lining311':
        from lining311 import job,page,baseline,candidate,compare,update,indices
        count=len(indices)
        done=job/'complete.json'
        failed=job/'failure.txt'
        options=dict(port=19211,indices=indices)
    if len(sys.argv)==1:job.mkdir()
    try:
        if len(sys.argv)==1:run(**options)
        else:guard(int(sys.argv[1]))
    except BaseException:
        text=traceback.format_exc()
        if not failed.exists():
            failed.write_text(text,encoding='utf8')
            update([],text[-500:],True)
            ctypes.windll.user32.MessageBoxW(None,text[-500:]+str(job),'Amemori comparison stopped',0x10010)
        raise
