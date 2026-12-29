"""A local watchdog for one bounded Amemori study. Never restart a child."""
import ctypes
import html
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]/'Art/_incoming/astraArt18/fitting'


def write(folder, filename, value):
    tmp = folder/(filename+'.tmp')
    tmp.write_text(value, encoding='utf8')
    for retry in range(10):
        try:
            tmp.replace(folder/filename)
            return
        except PermissionError:
            if retry == 9:
                raise
            time.sleep(.1)


def publish(stage, rows, done=False):
    print(stage, flush=True)
    write(Path(os.environ['AMEMORI_JOB']), 'progress.json',
          json.dumps(dict(stage=stage, rows=rows, done=done), ensure_ascii=False, indent=2))


def page(folder, worker, info, failure='', complete=False):
    running = not failure and not complete
    color = '#ff938c' if failure else '#69e1c0'
    name = html.escape(failure or info['stage'])
    refresh = '<meta http-equiv="refresh" content="10">' if running else ''
    rows = ''
    for r in info['rows']:
        if 'fps' in r:
            rows += (f"<tr><td>{r['version']}<td>{r['count']}<td>{r['fps']:.3f}<td>{r['hz']:.3f}"
                     f"<td>{r['p95']:.2f}<td>{r['debt']:+.3f}<td>{'達標' if r['passed'] else '未達標'}")
        else:
            rows += '<tr><td colspan="7">'+html.escape(str(r))
    write(folder,'status.html',f"""<!doctype html><html lang="zh-Hant"><meta charset="utf-8">{refresh}
<meta name="viewport" content="width=device-width,initial-scale=1"><title>雨森 · 即時物理</title>
<style>body{{background:#111a26;color:#e3eff9;max-width:920px;margin:6vh auto;padding:1rem;font:16px/1.6 system-ui}}
header,small{{color:#9cb8cf}}h2,a{{color:{color}}}table{{width:100%;text-align:right;border-collapse:collapse;font-variant-numeric:tabular-nums}}
td,th{{padding:10px;border-bottom:1px solid #2e4155}}div{{overflow:auto}}th{{color:#8cb6ed;white-space:nowrap}}</style>
<header>雨森　/　即時物理　·　{folder.name}</header><h2>{name}</h2>
<small>{time.strftime('%Y-%m-%d %H:%M:%S')}　監控 {os.getpid()}　工作 {worker}　{'每 10 秒更新' if running else '已停止更新'}</small>
<div><table><tr><th>版本<th>步數<th>FPS<th>物理 Hz<th>P95 ms<th>積欠增量 s<th>30 Hz{rows}</table></div>
<p>1× 即時播放須每秒繪製 30 個當前姿勢、推進 30 步且無持續積欠。局部計時與固定步回放另列。</p>
<a href="worker.log">工作紀錄</a>　<a href="progress.json">量測資料</a></html>""")


def alarm(folder, reason, test=False):
    write(folder, 'alarm.txt', time.ctime()+' '+reason)
    # The desktop alert must remain visible if the worker or its console exits.
    user = ctypes.windll.user32
    if not user.MessageBeep(0x30):
        raise ctypes.WinError()
    if not test:
        user.MessageBoxW(None, reason+'\n'+str(folder), 'Amemori study interrupted', 0x40030)


def guard(folder, script, test=False):
    info = dict(stage='啟動中', rows=[])
    pid = 0
    try:
        with (folder/'worker.log').open('x',encoding='utf8') as log:
            command = [sys.executable,'-B','-u',str(HERE/script)] if not test else [sys.executable,'-c','raise SystemExit(7)']
            child = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                    env={**os.environ,'AMEMORI_JOB':str(folder),'PYTHONUTF8':'1'})
            pid = child.pid
            write(folder,'pids.json',json.dumps(dict(worker=pid,guard=os.getpid(),script=script)))
            progress = folder/'progress.json'
            while True:
                detail=''
                active=folder/'active.txt'
                pulse=None
                if active.exists():
                    name=active.read_text(encoding='utf8')
                    if name.startswith(('focus411_', 'focus414_')) and name[9:].isdigit():
                        pulse=BASE/('perf'+name[5:8])/name/'pulse'
                        if pulse.exists():
                            detail=' · '+pulse.read_text(encoding='utf8')[:100]
                page(folder,pid,dict(info,stage=info['stage']+detail))
                try:
                    code = child.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    code = None
                if progress.exists():
                    info=json.loads(progress.read_bytes())
                if code is not None:
                    if code or not info.get('done'):
                        raise RuntimeError(f'Worker {pid} exited ({code}) without a successful completion. See worker.log.')
                    page(folder,pid,info,complete=True)
                    return
                if time.time()-max((folder/'worker.log').stat().st_mtime,
                                   pulse.stat().st_mtime if pulse and pulse.exists() else 0,
                                   progress.stat().st_mtime if progress.exists() else 0)>480:
                    raise RuntimeError(f'Worker {pid} has made no progress for 8 minutes. Check surviving processes.')
    except Exception as error:
        traceback.print_exc()
        try:
            page(folder,pid,info,str(error))
        finally:
            alarm(folder,str(error),test)
        if not test:
            raise


if __name__=='__main__':
    job = sys.argv[1]
    if job not in ('test','407','411','412','414'):
        raise ValueError(job)
    folder = BASE/('review'+job+'_'+str(time.time_ns()))
    folder.mkdir()
    print(folder,flush=True)
    guard(folder,'perf'+job+'.py',job=='test')
    if job=='test':
        assert 'exited (7)' in (folder/'alarm.txt').read_text()
        assert 'exited (7)' in (folder/'status.html').read_text(encoding='utf8')
        print('Watchdog exit, error page, file alarm and Windows notification sound request verified.')
