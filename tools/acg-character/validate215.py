"""Finish the matched views and tests on the existing local player."""
import mountedStudies as mounted_studies
import os
version=os.environ.get('CLOTH_STUDY','215')
if version=='215':
    from cloth215 import room,digest
elif version in ('223','227','231','237','238','240','242') or version in mounted_studies.controls:
    from importlib import import_module
    study=import_module('cloth'+version)
    room,digest=study.room,study.digest
elif version in ('217','219'):
    from cloth217 import room,digest
else:
    raise ValueError(version)
from pathlib import Path
from audit164 import audit
from travel185 import run
from challenge182 import capture
from hemRoll193 import follow
import os,sys,json,subprocess,ctypes,html,time,psutil,traceback,shutil
here=Path(__file__).resolve().parent
job=room/f'validation{version}'
log=job/'progress.log'
done=job/'complete.json'
failed=job/'failure.txt'


def page(title,terminal=False):
    if version=='219':
        from sweep219 import report
        return report(job,title,terminal)
    lines=log.read_text(encoding='utf8') if log.exists() else ''
    extra=room/f'risk{version}/progress.log'
    if extra.exists():lines+='\n'+extra.read_text()
    extra=room/f'other{version}/progress.log'
    if extra.exists():lines+='\n'+extra.read_text()
    content=f'<!doctype html><meta charset="utf-8"><title>雨森 {version} 驗證</title>'
    if not terminal:content+='<meta http-equiv="refresh" content="10">'
    content+='<style>body{font:17px/1.6 system-ui;background:#15202b;color:#e8f3fa;max-width:950px;margin:5vh auto}pre{white-space:pre-wrap}a{color:#ace}</style>'
    content+=f'<h1>雨森 {version} · 六個動作與採礦停頓</h1><h2>{html.escape(title)}</h2><p>{time.strftime("%Y-%m-%d %H:%M:%S")}</p><pre>{html.escape(lines)}</pre>'
    for file,label in [(f'load{version}.html','拉弓與跑步比較'),('accessory228/review.html','配件對照'),(f'risk{version}/review.html','三個動作回歸檢查'),('review.html','六個動作比對'),(f'hold{version}/review.html','採礦停頓比對')]:
        if (room/file).exists():content+=f'<p><a href="../{file}">{label}</a></p>'
    temp=job/f'{os.getpid()}.tmp'
    temp.write_text(content,encoding='utf8')
    temp.replace(job/'status.html')


def alert(msg):
    failed.write_text(msg,encoding='utf8')
    try:page('中斷 · '+msg[-300:],True)
    finally:ctypes.windll.user32.MessageBoxW(None,msg[-500:]+'\n'+str(job),f'Amemori study {version} stopped',0x10010)


def event(text):
    with log.open('a',encoding='utf8') as stream:print(time.strftime('%H:%M:%S'),text,file=stream)


def merge():
    folders=[room/f'risk{version}',room/f'other{version}']
    data={c['name']:c for d in folders for c in json.loads((d/'result.json').read_bytes())}
    if len(data)!=6:raise ValueError('Duplicate clip')
    for tag,names in [('challenge',['chr_atk_bow_cone','chr_swim_move','chr_roll_dodge_backward']),
                      ('faces',['chr_atk_sling_whirl','chr_run','chr_interact_pickup'])]:
        dest=room/tag
        dest.mkdir()
        for name in ['served.json','mount.json','studio.js']:
            if digest(folders[0]/name)!=digest(folders[1]/name):raise ValueError(name)
            shutil.copyfile(folders[0]/name,dest/name)
        (dest/'result.json').write_text(json.dumps([data[n] for n in names]))
        audit(dest)


def work():
    if version=='219':
        from sweep219 import sweep
        return sweep(job,event)
    if version in ('223','227','231','237','238','240','242') or version in mounted_studies.controls:
        base=study.base
        if version=='231':
            from cloth223 import room as base
        if version in ('237','238','240'):
            from cloth231 import room as base
        if version=='242':
            from cloth238 import room as base
        if version in mounted_studies.controls:
            _,base=mounted_studies.rooms(version)
        from risk215 import risk
        event('開始跑步、弓箭與後翻')
        run(room,f'risk{version}',['chr_run','chr_atk_bow_cone','chr_roll_dodge_backward'])
        risk(room,base)
    event('三個動作已量測，開始游泳、甩索與拾取')
    run(room,f'other{version}',['chr_swim_move','chr_atk_sling_whirl','chr_interact_pickup'])
    merge()
    event('六個動作已量測，開始 13 個近拍')
    capture({'chr_atk_bow_cone':[10,11,12,13,14,21,25],'chr_swim_move':[23,24,25,26],'chr_roll_dodge_backward':[6,13]},room,'bowShots')
    event('檢查後滾下擺')
    follow(room)
    event('檢查採礦停頓')
    mounted=version in mounted_studies.controls
    if mounted:
        if not (room/f'hold{version}').exists():
            study.hold(room)
            from compare258 import report
            report([155, int(mounted_studies.controls[version]), int(version)])
        recorded=json.loads((room/f'hold{version}/hold.json').read_bytes())
        if recorded['served']['studio.js']!=digest(room/'studio.js') or len(recorded['result']['steps'])!=61:
            raise ValueError('Mounted hold mismatch')
        if recorded['served']!=json.loads((room/'challenge/served.json').read_bytes()):
            raise ValueError('Different hold inputs')
    else:
        subprocess.run(['node',room/'surface.cjs','detail'],env={**os.environ,'OUT':f'hold{version}'},check=True)
    for script in ([] if mounted else ['hold213'])+['browserReplay200','review192','auditHem205']:
        event('執行 '+script)
        subprocess.run([sys.executable,'-B',here/(script+'.py'),f'{version}'],check=True)
    if version=='231':
        from survey231 import compare
        compare()
        event('六個動作的配件與 223 版布面比對完成')
    if version=='227':
        reference=json.loads((study.base.parent/'rain82cloth217/probe227/hold.json').read_bytes())['result']
        mounted=json.loads((room/'hold227/hold.json').read_bytes())['227']
        if reference!=mounted:
            raise ValueError('Rebuilt player changed the mounted hold')
        event('重建後 61 步採礦量測完全一致')
    event('核對與壓縮測試座標')
    for tag in ['bowShots','hemRoll']+([] if mounted else [f'hold{version}']):
        path=room/tag/'result.json'
        before=digest(path)
        subprocess.run(['compact.exe','/C','/Q',path],check=True)
        if digest(path)!=before:raise ValueError('Compression mismatch')
    event('量測完成，待檢視畫面與個別退步')


def guard(pid):
    parent=psutil.Process(pid)
    while not done.exists() and not failed.exists():
        if not parent.is_running() or time.time()-(job/'status.html').stat().st_mtime>120:
            raise RuntimeError('Supervisor stopped. Inspect worker and its children before any restart.')
        time.sleep(6)


def start():
    if not os.environ.get('ROOM_CDP_PORT'):raise ValueError('Existing session required')
    job.mkdir()
    page('啟動中')
    (job/'supervisor.pid').write_text(str(os.getpid()))
    command=[sys.executable,'-B',str(Path(__file__).resolve())]
    with (job/'worker.log').open('w') as stream:
        watcher=subprocess.Popen(command+['guard',str(os.getpid())])
        (job/'watchdog.pid').write_text(str(watcher.pid))
        worker=subprocess.Popen(command+['work'],stdout=stream,stderr=subprocess.STDOUT)
        (job/'worker.pid').write_text(str(worker.pid))
        while worker.poll() is None:
            if watcher.poll() is not None:raise RuntimeError('Watchdog stopped')
            if log.exists() and time.time()-log.stat().st_mtime>780:raise RuntimeError('Stage stalled. Inspect worker and its children.')
            page('檢查中')
            time.sleep(5)
        if worker.returncode:raise RuntimeError((job/'worker.log').read_text(errors='replace')[-900:])
    done.write_text(json.dumps(dict(player=digest(room/'studio.js'))))
    page('量測完成 · 待審查',True)


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='work':work()
    else:
        if len(sys.argv)==1 and job.exists():raise FileExistsError(job)
        try:
            if len(sys.argv)==1:start()
            else:guard(int(sys.argv[2]))
        except BaseException:
            if job.exists() and not failed.exists():alert(traceback.format_exc())
            raise
