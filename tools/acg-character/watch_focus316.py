"""Track bounded focus runs and publish deltas on completion."""
import contextlib,ctypes,html,io,json,os,sys,time,traceback
import psutil
from compare316 import compare,root
from focus316 import groups
out=root/'focus316_extra'
def publish(lines,done=False):
    page='<meta charset=utf-8>'+('' if done else '<meta http-equiv=refresh content=15>')
    page+='<title>Amemori 316</title><style>body{font:17px system-ui;margin:3em;background:#faf8f5;color:#292438}pre{line-height:1.65}</style><h1>雨森 316 · 局部回歸</h1>'
    page+='<p>更新時間 '+time.strftime('%Y-%m-%d %H:%M:%S')+'</p><pre>'+html.escape(lines)+'</pre>'
    temp=out/'status.tmp'
    temp.write_text(page,encoding='utf8')
    temp.replace(out/'status.html')
def alert(msg,test=False):
    (out/('alert-test.txt' if test else 'failed.txt')).write_text(msg)
    if not test:
        publish(msg,True)
        ctypes.windll.user32.MessageBoxW(None,msg[-450:], 'Amemori 316 interrupted',0x10010)
def watch():
    alert('Failure channel ready',True)
    (out/'watchdog.pid').write_text(str(os.getpid()))
    jobs={}
    for version,group,pid in zip(['315','316','316'],['first','first','extra'],sys.argv[1:],strict=True):
        folder=root/f'focus{version}_{group}'
        worker=None
        if not (folder/'timing.json').exists():
            worker=psutil.Process(int(pid))
            if not any('focus316.py' in a for a in worker.cmdline()):raise ValueError(pid)
        jobs[folder]=(worker,group)
    results={}
    while True:
        lines=[]
        for folder,(worker,group) in jobs.items():
            log=folder/'progress.log'
            done=folder/'timing.json'
            lines.append(folder.name)
            lines.append(log.read_text() if log.exists() else '第一個動作計算中')
            if done.exists():
                if folder not in results:
                    data=json.loads(done.read_text())
                    assert len(data['plan'])==len(groups[group])==len(log.read_text().splitlines())
                    buf=io.StringIO()
                    with contextlib.redirect_stdout(buf):compare(folder)
                    results[folder]=f"{data['seconds']:.1f} 秒\n"+buf.getvalue()
                lines.append(results[folder])
            elif not worker.is_running() or time.time()-(log if log.exists() else folder/'mount.json').stat().st_mtime>600:
                raise RuntimeError(folder.name+' stopped or no clip completed for 600s. Check workers before restarting.')
        end=len(results)==len(jobs)
        publish('\n'.join(['完成' if end else '進行中','315 → 測試值依序為外裙伸長 mm、前掛裙縱向誤差 mm、翻面、反向、穿腿紀錄',*lines]),end)
        if end:return
        time.sleep(10)
if __name__=='__main__':
    try:watch()
    except BaseException:alert(traceback.format_exc())
