"""Serial, monitored full-room audit. Own children only. Never start a browser or retry after failure."""
import argparse
import ctypes
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import traceback

from duo1230 import AUDIT, TARGET, CONTROL, base, check
from free_motion1229 import CLIPS
from watch407 import write
from report1230 import render

HERE = Path(__file__).resolve().parent
LOCK = AUDIT / 'active.lock'
LABEL = {'roen':'洛恩', 'yeh_chengxi':'葉'}
STYLES = ('original', 'alternate')
PHASE = {'contact':'連續碰撞', 'live':'新版即時播放', 'control':'舊版即時播放'}
ORDER = ['chr_run','chr_walk'] + [name for name in CLIPS if name not in ('chr_run','chr_walk')]
HIDDEN = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
STAMP = '%Y-%m-%d %H:%M:%S'


def save(directory, name, obj):
    write(directory, name, json.dumps(obj, ensure_ascii=False, indent=1, allow_nan=False))


def alarm(directory, reason, test):
    message = reason + '\n' + str(directory)
    write(directory, 'alarm.txt', time.strftime(STAMP) + '\n' + message)
    print(message, flush=True)
    user = ctypes.windll.user32
    if not user.MessageBeep(0x30):
        print('MessageBeep failed', flush=True)
    if not test:
        user.MessageBoxW(None, message, '洛恩與葉檢查中斷', 0x40030)


def contact_summary(result):
    frames = result['rows']
    summary = {'frames':len(frames), 'periodic':result['wrap'], 'after':result['after'],
               'rail_mm':round(result['peak'], 3), 'rail_tick':result['frame']}
    for domain in ('body', 'worn', 'web', 'surface'):
        pairs, confirmed, unresolved, between, local = {}, [], [], [], []
        for frame in frames:
            tick = frame['i']
            for name, v in frame[domain].items():
                if v['local'] or v['localSweep']:
                    local.append(tick)
                if v['uncertain'] or v['localUncertain']:
                    unresolved.append(tick)
                if not v['at'] and not v['sweep']:
                    continue
                confirmed.append(tick)
                if v['sweep']:
                    between.append(tick)
                part = pairs.setdefault(name, {'first':tick, 'last':tick, 'ticks':0, 'peak':0})
                part['last'] = tick
                part['ticks'] += 1
                part['peak'] = max(part['peak'], v['at'] + v['sweep'])
        summary[domain] = dict(ticks=len(set(confirmed)), brackets=len(set(unresolved)),
                               swept=len(set(between)), local=len(set(local)), pairs=pairs)
    return summary


def live_summary(value):
    return {k:value[k] for k in ('fps','fitHz','p50','p95','worst','growth','peakDebt','simRate',
            'fit50','draw50','replaced','seatReset','streamReset','elapsed','wraps','pass')}


def overview(rows, role, name):
    def contacts(style):
        v = rows.get('contact',{}).get('-'.join([role,style,name]))
        if not v:
            return '<td>—</td>'
        numbers = [v[g]['ticks'] for g in ('body','worn','web','surface')]
        brackets = sum(v[g]['brackets'] for g in ('body','worn','web','surface'))
        return ('<td class="'+('issue' if numbers[0] else '')+'">' +
                ' · '.join(str(n) for n in numbers)+f' / {v["frames"]} <small>({brackets})</small></td>')
    def live(phase):
        v = rows.get(phase,{}).get(role+'-original-'+name)
        if not v:
            return '<td>—</td>'
        state = 'ok' if v['pass'] else 'issue'
        return f'<td class="{state}">{v["fps"]:.1f} · {v["p95"]:.0f} · {v["growth"]:+.2f}</td>'
    return '<tr><th>'+name.removeprefix('chr_')+'</th>'+''.join(map(contacts,STYLES))+live('live')+live('control')+'</tr>'


def page(folder, status, rows):
    active = status['state']=='running'
    error = status.get('error')
    refresh = '<meta http-equiv="refresh" content="10">' if active else ''
    if active:
        title = PHASE.get(status['phase'],'核對版本與監控')
    else:
        title = '檢查中斷' if error else '量測完成 · 接觸與效能需另行判讀'
    report = '<a href="review.md">完整報告</a>' if status['state']=='complete' else ''
    tables = ''
    for role, label in LABEL.items():
        tables += '<h2>'+label+'</h2><div><table><thead><tr><th>動作</th><th>原色碰撞</th><th>替色碰撞</th><th>新版播放</th><th>舊版播放</th></tr></thead><tbody>'
        tables += ''.join(overview(rows,role,name) for name in ORDER)+'</tbody></table></div>'
    recent = html.escape(error or status.get('last',''))
    done, total = status['done'],status['total']
    write(folder,'status.html',f"""<!doctype html><html lang="zh-Hant"><meta charset="utf-8">{refresh}
<meta name="viewport" content="width=device-width,initial-scale=1"><title>洛恩與葉 · 動作檢查</title>
<style>
body{{background:#101920;color:#eef4f6;margin:2rem auto;padding:0 1rem;max-width:1070px;font:15px/1.6 system-ui}}
h1{{font-size:1.5rem}}h2{{font-size:1.15rem;margin:1.3rem 0 .2rem}}small,header{{color:#a3b7c8}}
.issue{{color:#ffb68b}}.ok,a{{color:#79dec5}}progress{{width:100%;accent-color:#58c2a9}}
div{{overflow-x:auto}}table{{width:100%;font-variant-numeric:tabular-nums;border-collapse:collapse;white-space:nowrap;text-align:right}}
th,td{{border-bottom:1px solid #30404c;padding:.35rem .6rem}}tbody th{{font-weight:500;text-align:left}}
thead{{color:#adcef3}}p{{overflow-wrap:anywhere}}a{{margin-right:1rem}}
</style><header>洛恩與葉　／　29 個非戰鬥空手動作　·　{folder.name}</header>
<h1>{title}　{done} / {total}</h1><progress value="{done}" max="{total}"></progress>
<small>{status['updated']}　監控 {status['guard']}　工作 {status.get('worker','—')}　{'每 10 秒更新' if active else '已停止更新'}</small>
<p class="{'issue' if error else ''}">{recent}</p>
<a href="worker.log">工作紀錄</a><a href="status.json">進度</a><a href="summary.json">逐項結果</a>{report}
<p>碰撞欄依序為肢體、手部與穿戴物、背帶與上衣、外露皮膚與衣物的接觸幀數，斜線後為總幀數。括號為各類未決區間數之和。接觸可能是正常貼合。</p>
<p>播放欄為原色每秒新畫面數、幀距 P95（毫秒）、20 秒內時鐘落後增量（秒）。橙色標示未通過播放門檻或肢體相交。每幀更新仍須與固定步物理分開驗證。</p>
{tables}</html>""")

def read(path):
    return json.loads(path.read_bytes())


def sentinel(folder, test):
    """An independent process stays available if the parent disappears."""
    write(folder, 'watch.pid', str(os.getpid()))
    path = folder/'status.json'
    while True:
        status = read(path)
        if status['state'] != 'running':
            return
        if time.time() - status['stamp'] > (2 if test else 65):
            status.update(state='interrupted', error='監控心跳停止，請先確認現有工作進程及分頁。')
            save(folder, 'status.json', status)
            try:
                page(folder, status, read(folder/'summary.json'))
            finally:
                alarm(folder, status['error'], test)
            return
        time.sleep(.5 if test else 5)


def supervise(folder, test):
    folder.mkdir()
    status = dict(started=time.strftime(STAMP), phase='checking', done=0,
                  total=len(LABEL)*len(ORDER)*(len(STYLES)+2), state='running',
                  guard=os.getpid(),last='啟動監控')
    rows = {p:{} for p in PHASE}
    guard = child = None
    owns_lock = False

    def publish():
        status.update(updated=time.strftime(STAMP), stamp=time.time(),
                      done=sum(len(items) for items in rows.values()))
        if status['state']=='running' and (folder/'alarm.txt').exists():
            raise RuntimeError('Monitor heartbeat was lost')
        save(folder, 'status.json', status)
        page(folder, status, rows)

    try:
        if not test:
            with LOCK.open('x',encoding='ascii') as lock:
                lock.write(f'{folder.name} {os.getpid()}\n')
                owns_lock=True
        save(folder, 'summary.json', rows)
        publish()
        guard = subprocess.Popen([sys.executable, '-B', '-u', __file__, folder.name,
                                  '--sentinel']+(['--test'] if test else []), creationflags=HIDDEN)
        status['sentinel'] = guard.pid
        candidate = 'test' if test else check(live=True)
        status['player'] = candidate
        for phase in PHASE:
            mode = 'contact' if phase=='contact' else 'live'
            stage, pin = (base.TARGET, CONTROL) if phase=='control' else (TARGET,candidate)
            styles = STYLES if mode=='contact' else STYLES[:1]
            expected = [f'{role}-{style}-{name}' for role in LABEL for style in styles for name in ORDER]
            part = folder.name+'-'+phase
            raw = AUDIT/part
            if raw.exists():
                raise FileExistsError(raw)
            env = dict(os.environ,ROOM_CDP_PORT='19383',MODE=mode,SECONDS_1230='20',
                       PLAYER_1230=pin,ROLE='',STYLE='')
            command = ['node', str(HERE/'worker1230.cjs'), stage.name, part, *ORDER]
            if test:
                command = [sys.executable, '-c', 'import time;time.sleep(1);raise SystemExit(7)']
            with (folder/'worker.log').open('a',encoding='utf8') as logging:
                child = subprocess.Popen(command, cwd=HERE, stdout=logging, stderr=subprocess.STDOUT,
                                         env=env, creationflags=HIDDEN)
            status.update(phase=phase, worker=child.pid, raw=part, last='載入原版角色與服裝')
            publish()
            last_write=time.time()
            while True:
                code = child.poll()
                if guard.poll() is not None:
                    raise RuntimeError('Independent monitor exited')
                log=raw/'progress.log'
                if log.exists():
                    last_write=log.stat().st_mtime
                    lines=log.read_text(encoding='utf8', errors='replace').splitlines()
                    if lines:
                        status['last']=lines[-1]
                receipt=raw/'completed.jsonl'
                if receipt.exists():
                    for line in receipt.read_bytes().splitlines(keepends=True)[len(rows[phase]):]:
                        if not line.endswith(b'\n'):
                            break
                        meta=json.loads(line)
                        key=meta['key']
                        if key!=expected[len(rows[phase])] or meta['mode']!=mode:
                            raise RuntimeError('Invalid receipt '+key)
                        value=read(raw/(key+'.json'))
                        if value['name']!=meta['name']:
                            raise RuntimeError('Wrong clip '+key)
                        rows[phase][key] = contact_summary(value) if mode=='contact' else live_summary(value)
                        save(folder,'summary.json',rows)
                publish()
                if code is not None:
                    if code:
                        raise RuntimeError(f'{phase} worker exited {code}. '+status['last'][:240])
                    plan=read(raw/'plan.json')
                    if (list(rows[phase])!=expected or not status['last'].endswith(' COMPLETE') or
                        plan['served']['studio.js']!=pin or plan['clips']!=ORDER or
                        plan['roles']!=list(LABEL) or plan['styles']!=list(styles)):
                        raise RuntimeError('Incomplete or mismatched '+phase)
                    break
                if time.time()-last_write>350:
                    raise RuntimeError(f'Stalled {phase}, inspect PID {child.pid} and {part}/tabs.jsonl')
                time.sleep(.25 if test else 3)
        if status['done']!=status['total']:
            raise RuntimeError('Missing audit receipts')
        render(folder, rows)
        status.update(state='complete', worker=None, last='全部測試已完成，請檢視接觸區間與播放結果。')
        publish()
        print('COMPLETE', flush=True)
    except BaseException as e:
        write(folder,'failure.log',traceback.format_exc())
        status.update(state='failed', error=str(e) or type(e).__name__)
        try:
            publish()
        finally:
            alarm(folder,status['error'],test)
        if not (test and 'worker exited 7' in status['error']):
            raise
    finally:
        if owns_lock and (not child or child.poll() is not None):
            LOCK.unlink()
        if guard:
            guard.wait(timeout=15)


def self_test(folder):
    supervise(folder,True)
    if 'worker exited 7' not in (folder/'alarm.txt').read_text(encoding='utf8'):
        raise RuntimeError('Missing worker alarm')
    sim=AUDIT/(folder.name+'-interrupt')
    sim.mkdir()
    state=read(folder/'status.json')
    state.update(state='running',stamp=time.time()-10)
    save(sim,'status.json',state)
    save(sim,'summary.json',{})
    subprocess.run([sys.executable,'-B',__file__,sim.name,'--sentinel','--test'],check=True,timeout=15)
    if read(sim/'status.json')['state']!='interrupted' or not (sim/'alarm.txt').exists():
        raise RuntimeError('Missing interruption alarm')
    if not ctypes.windll.user32.MessageBoxW:
        raise RuntimeError('Windows notification API unavailable')
    for report in (AUDIT/'surface1').glob('*-chr_run.json'):
        result=contact_summary(read(report))
        if result['frames']!=24 or not result['surface']['ticks']:
            raise RuntimeError('Unexpected sample')
    print('Verified child exit, lost heartbeat, durable alerts, report generation and desktop alert API.')


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('name')
    args.add_argument('--test',action='store_true')
    args.add_argument('--sentinel',action='store_true')
    opts=args.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+',opts.name):
        raise ValueError('Invalid audit name')
    folder=AUDIT/opts.name
    if opts.sentinel:
        sentinel(folder,opts.test)
    elif opts.test:
        self_test(folder)
    else:
        supervise(folder,False)
