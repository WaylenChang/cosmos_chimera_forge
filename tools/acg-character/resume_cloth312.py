"""Read-only Amemori shared cloth handoff. Never launch workers or alter evidence."""
import argparse
import hashlib
import json
import math
import shutil
import time
from pathlib import Path
from urllib.request import urlopen
import psutil
from resume_amemori import ROOT, GLB, MODEL

HERE = Path(__file__).resolve().parent
PINS = {
    155: (18956, json.loads((HERE / 'cloth155_pins.json').read_bytes())['155']['studio.js']),
    294: (19094, '261e703366afa68b540da708c6b3f3d8155f279376b15e3e973e8612ffc83473'),
    307: (19107, 'd7eb19226743d6aedd7cd3dedab61248e016c7ccd9555d54720b959f22f80e25'),
    309: (19109, '3b7607663a7e0f6645aff934d73b5fd7edfb83adcca379ef9e138c8436183a2c'),
    312: (19112, '6ec27aba2a2ddd325d093b16e7755d45bedaafcdc04e701ad4084a3d9982e8f6'),
}
JOBS = [(294,'survey294',159,5935),(307,'survey307',159,5935),
        (309,'survey309',159,5935),(309,'wrap309',5,175),(312,'cycle312',34,886)]


def folder(v):
    return ROOT / ('rain82drape155' if v == 155 else f'rain82cloth{v}')


def require(ok, reason):
    if not ok:
        raise ValueError(str(reason))


def verify(v, live=False):
    port, player = PINS[v]
    for name, expected in [('studio.js',player),(MODEL,GLB)]:
        path = folder(v) / name.replace('-astra_fit','')
        require(hashlib.sha256(path.read_bytes()).hexdigest() == expected, path)
        if live:
            with urlopen(f'http://127.0.0.1:{port}/{name}', timeout=10) as r:
                require(hashlib.sha256(r.read()).hexdigest() == expected, f'Wrong served {name}')
    print(v, 'player and model match', 'served and local' if live else 'local')


def process(job, role):
    f = job / (role+'.pid')
    if not f.is_file():
        return 'missing PID'
    pid = int(f.read_text())
    try:
        p = psutil.Process(pid)
        if p.create_time() > f.stat().st_mtime + 2:
            return f'{pid} reused'
        args = ' '.join(p.cmdline()).replace(chr(92),'/')
        marker = ('cycle312.cjs' if job.name == 'cycle312' else 'wrap309.cjs'
                  if job.name == 'wrap309' else 'coverage.cjs') if role=='worker' else 'watch156.py'
        if role=='worker' and Path(p.cwd()).resolve()!=job.parent.resolve():
            return f'{pid} different working directory'
        if marker not in args or (role!='worker' and job.name not in args):
            return f'{pid} different command'
        return f'{pid} live' if p.is_running() else f'{pid} stopped'
    except psutil.NoSuchProcess:
        return f'{pid} exited'
    except psutil.AccessDenied:
        return f'{pid} unverified'


def records(path):
    with path.open('rb') as stream:
        for line in stream:
            if not line.endswith(b'\n'):
                break
            clip, = json.loads(line)
            yield clip


def check_duplicate(job):
    src, duplicate = job/'clips.jsonl', job/'result.json'
    if not (job/'complete.json').is_file() or not duplicate.is_file() or not src.is_file():
        return 0
    if duplicate.resolve()!=duplicate.absolute() or duplicate.is_symlink():
        return 0
    data=json.loads(duplicate.read_bytes())
    with src.open('rb') as stream:
        for line,c in zip(stream,data,strict=True):
            require(line.endswith(b'\n') and json.loads(line)==[c], 'Archive mismatch')
    return duplicate.stat().st_size


def inspect_job(v, name, count, total):
    job=folder(v)/name
    done,failed=job/'complete.json',job/'failure.txt'
    require(not (done.exists() and failed.exists()),f'Conflicting receipts in {job}')
    status='COMPLETE' if done.is_file() else 'FAILED' if failed.is_file() else 'UNVERIFIED'
    if status!='COMPLETE':
        procs={k:process(job,k) for k in ('worker','supervisor','watchdog')}
        print(name,procs)
        page=job/'status.html'
        if status!='FAILED' and all(x.endswith(' live') for x in procs.values()):
            status='RUNNING' if page.exists() and time.time()-page.stat().st_mtime<120 else 'STALE'
    if status=='RUNNING':
        last=job/'progress.log'
        if not last.exists():last=job/'worker.pid'
        age=time.time()-last.stat().st_mtime
        if age>1260:status='STALE'
        print(f'  Seconds since record or launch: {age:.0f}')
    print(status,job/'status.html')
    if failed.exists():
        print('Read',failed)
    for ver in ([309,312] if name=='cycle312' else [v]):
        prefix=f'{ver}-' if name=='cycle312' else ''
        served=json.loads((job/(prefix+'served.json')).read_bytes())
        require(served=={'studio.js':PINS[ver][1],MODEL:GLB}, f'{name} input mismatch')
        mount=json.loads((job/(prefix+'mount.json')).read_bytes())
        require(mount['role']=='amemori_sumiha' and mount['layer']=='dressed' and mount['bend'],name)
        require(all(mount['outfit'][k]=='original' for k in 'pack middle bottoms hat footwear hands ear'.split()),name)
        require(all(mount['outfit'][k]=='off' for k in 'inner outer studio_frames'.split()),name)
    source=job/'clips.jsonl'
    n=frames=screen=0
    names=[]
    for c in records(source) if source.exists() else []:
        rows=c['rows']
        require(rows and all(math.isfinite(r['t']) for r in rows),c['name'])
        if name.startswith('survey'):
            end=c['duration']
            require(len(rows)==math.ceil(end*30-1e-7)+1 and
                    all(abs(r['t']-min(i/30,end))<1e-10 for i,r in enumerate(rows)), c['name'])
        else:
            require(len(rows)==math.ceil(c['duration']*30)+3 and
                    all(r['t']==i/30 for i,r in enumerate(rows)),c['name'])
        if v>=309:
            require((job/f'{n}.jpg').stat().st_size>2000, c['name'])
            require(all(len(r['pieces'])==45 for r in rows),c['name'])
            screen+=not any(r['thighs'] or any(r['hits']) or any(x[4] or x[5] for x in r['pieces'].values()) for r in rows)
        names.append(c['name'])
        n+=1
        frames+=len(rows)
    print(f'  {n}/{count} records, {frames}/{total} poses',
          f'  {screen} clear on lower orientation and arm/thigh contact only' if v>=309 else '')
    if status=='COMPLETE':
        with source.open('rb') as stream:
            stream.seek(-1,2)
            require(stream.read()==b'\n','Unterminated archive')
        receipt=json.loads(done.read_bytes())
        require((n,frames)==(count,total),name)
        if name=='cycle312':
            require(receipt['pairs']==17 and receipt['frames']==total and names[::2]==names[1::2],name)
        else:
            require(receipt['clips']==n and receipt['poses']==frames and len(set(names))==n,name)
        size=check_duplicate(job)
        if size:print('  Identical secondary export, review before cleanup:',job/'result.json',size)
    require(status in ('COMPLETE','RUNNING'),f'Investigate {name} before any restart')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live',type=int,choices=PINS,nargs='+',default=[],help='Check only these already served local ports')
    args=parser.parse_args()
    errors=[]
    for v in PINS:
        try:verify(v,v in args.live)
        except Exception as e:errors.append(f'{v}: {e}')
    for item in JOBS:
        try:inspect_job(*item)
        except Exception as e:errors.append(f'{item[1]}: {e}')
    print(f'Free space {shutil.disk_usage(ROOT).free/2**30:.1f} GiB. No files changed.')
    if errors:raise SystemExit('\n'.join(errors))

if __name__=='__main__':main()
