"""Local, read-only view of the running Cosmos production queue."""
import argparse
import hashlib
from datetime import datetime
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import os
import math
import mimetypes
from pathlib import Path
import re
import sys
import threading
import time
from urllib.parse import urlsplit, parse_qs, unquote

from PIL import Image, ImageOps
import psutil

WEB = Path(__file__).resolve().parent
JOB = WEB.parents[1] / "Art/_incoming/ensemble_1228"
sys.path.insert(0, str(JOB))
from inventory import BASE, STUDIO, now

VENDOR = {"/"+f:WEB.parents[1]/'vendor'/f for f in ['three.min.js','GLTFLoader.js','OrbitControls.js']}
STATIC = {'/pose.js':'pose.js','/': 'index.html', '/app.js': 'app.js', '/ui.css': 'ui.css', '/orbit.svg': 'orbit.svg'}
IMAGES = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp'}
ROLES = {item['role']: item for item in json.loads((JOB / 'inventory.json').read_text(encoding='utf-8'))}
IO_LIMIT = threading.BoundedSemaphore(4)

def get_text(path, n=2_000_000):
    try:
        with path.open('rb') as src:
            if src.seek(0,2) > n:
                src.seek(-n, 2)
                src.readline()
            else:
                src.seek(0)
            return src.read(n).decode('utf-8-sig', errors='replace').strip()
    except OSError:
        return ''

def alive(pair):
    if not pair:
        return None
    try:
        return abs(psutil.Process(pair[0]).create_time() - pair[1]) < .005
    except (psutil.Error, OSError):
        return False

def system_status(state, stamp, watch, check=alive):
    live = state['mode'] == 'running'
    errors = []
    health = {}
    for k, label in [('controller','排程'),('child','Agent'),('watchdog','監看程序')]:
        pair = state.get(k)
        health[k] = {'pid': pair[0] if pair else None, 'live': check(pair) if live else None}
        if live and health[k]['live'] is False:
            errors.append(label + '程序已離線' if k != 'watchdog' else '監看程序已離線')
    def age(iso):
        return (stamp - datetime.fromisoformat(iso)).total_seconds() if iso else math.inf
    if live:
        if age(state['updated']) > 90:
            errors.append('排程狀態超過 90 秒未更新')
        if watch.get('owner') != state['controller'] or age(watch.get('seen')) > 60:
            errors.append('監看心跳逾時')
        if state.get('activity') and age(state['activity']) > 1200:
            errors.append('20 分鐘未偵測到製作活動')
    if state['mode'] in ('failed','interrupted'):
        errors.append(state['stage'])
    return {'health':health, 'errors':errors, 'watch':watch.get('seen')}

def events(text):
    result = []
    last = ''
    for line in text.splitlines():
        m = re.match(r'^(\d{4}-\d\d-\d\dT\S+)  (.+)$',line)
        if not m:
            continue
        ts, msg = m.groups()
        role, sep, note = msg.partition('  ')
        kind = 'stage'
        if role in ROLES and sep:
            last = role
            if note.startswith(('checked ','review ')):
                kind = note.split()[0]
        elif msg.startswith('Assigned ') and msg[9:] in ROLES:
            last = role = msg[9:]
            kind, note = 'start', 'Agent 已接手角色'
        else:
            kind = 'alert' if msg.startswith('ALERT ') else 'system'
            role, note = (last if kind == 'alert' else ''), msg
            if kind=='alert':
                # A shared rig alert can be emitted while another artist owns lane A.
                named=next((word for word in re.findall(r'chr_[a-z0-9_]+',msg) if word in ROLES),None)
                if named: role=named
        result.append([ts, role, kind, note[:800]])
    return result

def worker_events(root, role):
    rows = []
    for line in get_text(root/'workers.log', 100_000).splitlines():
        m = re.match(r'^(\d{4}-\d\d-\d\dT\S+) (.+?) (\d+) (started|exit -?\d+)$',line)
        if not m:
            continue
        ts, name, pid, event = m.groups()
        status = '啟動' if event == 'started' else ('完成' if event == 'exit 0' else '退出碼 '+event.split()[-1])
        rows.append([ts, role, 'worker' if not status.startswith('退出') else 'alert', f'{name} · {status} · PID {pid}'])
    return rows

@lru_cache(maxsize=200)
def resolved(root):
    return root.resolve()

def asset(role, path):
    if role not in ROLES:
        raise ValueError
    root = BASE / role
    if path.startswith('@'):
        files = {v['view']:Path(v['path']) for v in ROLES[role]['views']}
        f = files.get(path[1:])
        if not f or f.parent != root:
            raise ValueError
    else:
        root = root / STUDIO
        if any(c in path for c in ('\\',':','\0')) or any(p in ('','..','.') for p in path.split('/')):
            raise ValueError
        f = root / path
    if f.suffix.lower() not in IMAGES or not f.resolve().is_relative_to(resolved(root)):
        raise ValueError
    return f

def scan(root):
    # Drive file attributes are available with Windows directory enumeration.
    # Calling Path.stat for each render can take tens of seconds.
    images, logs = [], {}
    def collect(d, level, prefix):
        with os.scandir(d) as entries:
            for f in entries:
                if f.name.startswith('.') or f.is_symlink():
                    continue
                if f.is_dir(follow_symlinks=False):
                    if level<4 and not getattr(f.stat(follow_symlinks=False),'st_file_attributes',0)&1024:
                        collect(f.path,level+1,prefix+f.name+'/')
                    continue
                if not prefix and f.name == 'workers.log':
                    logs[f.name]=f.stat(follow_symlinks=False).st_mtime_ns
                if os.path.splitext(f.name)[1].lower() not in IMAGES:
                    continue
                st = f.stat(follow_symlinks=False)
                if st.st_size >= 32 and st.st_mtime < time.time()-0.8:
                    images.append([prefix+f.name,int(st.st_mtime*1000),st.st_size])
    collect(root,0,'')
    images.sort(key=lambda im:(im[1],im[0]),reverse=True)
    return images, logs

@lru_cache(maxsize=48)
def log_data(root,role,kind,mtime):
    return worker_events(root,role)

CACHE = {}
REFRESH = {}
LOCK = threading.Lock()
def refresh_role(role):
    root = BASE / role / STUDIO
    try:
        images,logs=scan(root)
        data=dict(images=images,issue='',workers=[],stageFile='',scanning=False)
        for kind,mtime in logs.items():
            data['stageFile' if kind=='stage.txt' else 'workers']=log_data(root,role,kind,mtime)
    except OSError:
        data=dict(CACHE.get(role,{}),issue='暫時無法讀取 G 槽製作目錄，正在重試',scanning=False)
    with LOCK:
        CACHE[role]=data
        REFRESH[role]=time.monotonic()

def gallery(role,status):
    with LOCK:
        prev=REFRESH.get(role,0)
        delay=1.7 if status=='active' or CACHE.get(role,{}).get('issue') else 30
        if time.monotonic()-prev>delay:
            REFRESH[role]=math.inf
            threading.Thread(target=refresh_role,args=(role,),daemon=True).start()
        return CACHE.get(role,{'scanning':True})

def snapshot(selected, follow=''):
    stamp = now()
    lanes, all_logs, errors = [], [], []
    fields=('mode','updated','role','stage','activity','started','event')
    indexed={}
    for lane, folder in [('A',JOB),('B',JOB/'lane_B'),('C',JOB/'lane_C'),('D',JOB/'lane_D')]:
        if lane!='A' and not (folder/'state.json').exists():
            continue
        status = json.loads((folder/'state.json').read_text(encoding='utf-8-sig'))
        watch = json.loads(get_text(folder/'watch.json') or '{}')
        agent={k:status.get(k) for k in fields}
        agent['lane']=lane
        agent.update(system_status(status,stamp,watch))
        errors.extend(f'Agent {lane} · {err}' for err in agent['errors'])
        lanes.append(agent)
        for ts,who,kind,text in events(get_text(folder/'events.log')):
            if kind=='system': text=f'Agent {lane} · {text}'
            all_logs.append([ts,who,kind,text])
        for row in status['rows']:
            key=row['role']
            if key not in ROLES: raise ValueError('Unknown role')
            if key in indexed and row['status']=='waiting': continue
            if indexed.get(key,{}).get('status')=='active' and row['status']=='active':
                errors.append('Multiple active owners: '+key)
            row['lane']=lane if row['status']!='waiting' else ''
            row['offline']=bool(agent['errors']) or agent['mode']!='running'
            row['folder']=ROLES[key]['folder']
            row.pop('usage',None)
            indexed[key]=row
    job = JOB/'rig428'
    fitter = json.loads(get_text(job/'state.json') or '{}')
    if fitter.get('mode') == 'running':
        watch = json.loads(get_text(job/'watch.json') or '{}')
        if not alive(fitter.get('controller')) or not alive(fitter.get('watch')):
            errors.append('雨森 428 骨架排程離線')
        elif watch.get('owner') != fitter['controller'] or (stamp-datetime.fromisoformat(watch['seen'])).total_seconds()>60:
            errors.append('雨森 428 骨架監看逾時')
        elif (stamp-datetime.fromisoformat(fitter['updated'])).total_seconds()>420:
            errors.append('雨森 428 骨架進度逾時')
    elif fitter.get('mode')=='failed':
        errors.append('雨森 428 骨架排程異常')
    for key,info in fitter.get('rows',{}).items():
        if key not in indexed: continue
        indexed[key]['rig']=info
        if info['status']=='failed':
            errors.append('雨森骨架替換失敗 · '+key)
    for ts,who,kind,text in events(get_text(job/'events.log')):
        if who in indexed:
            if kind!='alert':
                phase,_,text=text.partition('  ')
                kind={'failed':'alert','ready':'rigOK'}.get(phase,'rig')
            all_logs.append([ts,who,kind,text])
    notes=json.loads(get_text(JOB/'claims/state.json') or '{}')
    if notes.get('mode')=='active':
        heart=json.loads(get_text(JOB/'claims/watch.json') or '{}')
        if notes.get('error') or not alive(notes.get('controller')) or not alive(notes.get('watch')):
            errors.append('角色說明文件更新異常')
        elif heart.get('owner')!=notes.get('controller') or (stamp-datetime.fromisoformat(heart['seen'])).total_seconds()>60 or (stamp-datetime.fromisoformat(notes['updated'])).total_seconds()>180:
            errors.append('角色說明文件更新逾時')
    for key in notes.get('notes',{}):
        if key in indexed:indexed[key]['hasNote']=True
    rows=list(indexed.values())
    candidates=[a for a in lanes if a['mode'] in ('running','queued') and a['role'] in indexed]
    target=next((a for a in candidates if a['lane']==follow),None)
    if selected:
        if selected not in indexed: raise ValueError('Unknown selection')
        target=next((a for a in lanes if a['lane']==indexed[selected]['lane']),None)
    if not target:
        target=(candidates or [max(lanes,key=lambda a:a['updated'])])[0]
    last=max((r for r in rows if r['status']!='waiting'),key=lambda r:r.get('ended') or r.get('started') or '',default=rows[0])
    role=selected or (target['role'] if target['role'] in indexed else last['role'])
    quota=json.loads(get_text(JOB/'quota/policy.json') or '{}')
    relay=json.loads(get_text(JOB/'quota/relay.json') or '{}')
    if relay.get('mode')=='running':
        if not alive(relay.get('owner')) or not alive(relay.get('watch')):
            errors.append('配額交接服務離線')
        if (stamp-datetime.fromisoformat(relay['updated'])).total_seconds()>240:
            errors.append('配額交接服務逾時')
    for lane in relay.get('issues',[]):errors.append('配額交接異常 · '+lane)
    if quota.get('error'):errors.append('無法讀取用量，暫停新派工')
    for key,check in quota.get('completed',{}).items():
        if key in indexed:
            all_logs.append([check['at'],key,'usage','Agent '+check['lane']+' · 已用 '+str(check['used'])+'% · 剩餘 '+str(100-check['used'])+'%'])
    board=dict(target,quota=quota,rigService={k:fitter.get(k) for k in ('mode','role','stage','updated')})
    board.update(server=stamp.isoformat(timespec='seconds'),selected=role,lanes=lanes,
                 rows=rows,errors=errors,logs=sorted(all_logs,key=lambda row:row[0]),
                 workers=[],images=[],issue='',stageFile='')
    item=indexed[role]
    for agent in candidates:
        if agent['mode']=='running': gallery(agent['role'],'active')
    if item['status']!='waiting':
        board.update(gallery(role,item['status']))
    return board

@lru_cache(maxsize=240)
def preview(role, name, rev, mode):
    path=asset(role,name)
    # Derivatives are held in memory only. The original files stay on Drive.
    with Image.open(BytesIO(path.read_bytes())) as im:
        im.draft('RGB', (400,400))
        im = ImageOps.exif_transpose(im)
        if mode == 'face':
            box = im.getbbox()
            if box:
                im = im.crop(box)
            w,h = im.size
            side = min(w, round(h*.245))
            im = im.crop(((w-side)//2,0,(w+side)//2,side))
            im.thumbnail((112,112),Image.Resampling.LANCZOS)
        else:
            im.thumbnail((240,180),Image.Resampling.LANCZOS)
        stream = BytesIO()
        im.save(stream,format='WEBP',quality=86)
        return stream.getvalue()

@lru_cache(maxsize=4)
def full_image(role,name,rev):
    path=asset(role,name)
    return path.read_bytes(),IMAGES[path.suffix.lower()]

class Monitor(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def send_bytes(self,data,mime,cache='no-store'):
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control',cache)
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self' blob: data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        try:
            if self.headers.get('Host') not in [f'{h}:{self.server.server_port}' for h in ('127.0.0.1','localhost')]:
                return self.send_error(403)
            url = urlsplit(self.path)
            query = parse_qs(url.query)
            if url.path.startswith('/api/note/'):
                role=unquote(url.path[10:])
                if role not in ROLES:return self.send_error(404)
                p=(BASE/role/'20261228_STATUS.md').resolve(strict=True)
                if p.parent!=(BASE/role).resolve(strict=True) or p.name!='20261228_STATUS.md':return self.send_error(404)
                note=get_text(p,16000)
                if not note.startswith('# '+role+' · 20261228 studio'):return self.send_error(404)
                return self.send_bytes(note.encode(),'text/plain; charset=utf-8')
            if url.path in VENDOR:
                return self.send_bytes(VENDOR[url.path].read_bytes(),'text/javascript','private, max-age=86400')
            if url.path.startswith('/api/model/'):
                role=unquote(url.path[11:])
                if role not in ROLES: return self.send_error(404)
                state=json.loads(get_text(JOB/'rig428/state.json') or '{}')
                info=state.get('rows',{}).get(role,{})
                if info.get('status')!='ready': return self.send_error(404)
                folder=info.get('folder','')
                if not re.fullmatch('20261228_amemori428_v01/build[0-9]{2}',folder): return self.send_error(404)
                root=(BASE/role).resolve(strict=True)
                live=json.loads(get_text(root/'20261228_current.json') or '{}')
                if live.get('role')!=role or live.get('glb')!=folder+'/Amemori428.glb': return self.send_error(409)
                f=(root/live['glb']).resolve(strict=True)
                if not f.is_relative_to(root) or f.stat().st_size>300_000_000: return self.send_error(404)
                with IO_LIMIT:
                    data=f.read_bytes()
                    if hashlib.sha256(data).hexdigest()!=live['sha256']['glb']:return self.send_error(409)
                return self.send_bytes(data,'model/gltf-binary')
            if url.path in STATIC:
                p = WEB / STATIC[url.path]
                return self.send_bytes(p.read_bytes(),mimetypes.guess_type(p)[0] or 'application/octet-stream')
            if url.path == '/api/board':
                board = snapshot(query.get('role',[''])[0],query.get('lane',[''])[0])
                return self.send_bytes(json.dumps(board,ensure_ascii=False).encode(),'application/json; charset=utf-8')
            if url.path.startswith('/media/'):
                role, name = unquote(url.path[7:]).split('/',1)
                mode=query.get('size',[''])[0]
                rev = query.get('v',[''])[0]
                cache = 'private, max-age=86400' if rev or name.startswith('@') else 'no-cache'
                if mode in ('face','thumb'):
                    with IO_LIMIT:
                        body=preview(role,name,rev,mode)
                    return self.send_bytes(body,'image/webp',cache)
                data,mime=full_image(role,name,rev)
                return self.send_bytes(data,mime,cache)
            self.send_error(404)
        except (ConnectionResetError,ConnectionAbortedError,BrokenPipeError):
            return
        except (ValueError,KeyError,FileNotFoundError,StopIteration):
            self.send_error(404)
        except OSError:
            self.send_error(503)

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port',default=19777,type=int)
    args = parser.parse_args()
    # Preload the current role once, then scan only while a client is viewing it.
    snapshot('')
    ThreadingHTTPServer.request_queue_size=48
    with ThreadingHTTPServer(('127.0.0.1',args.port),Monitor) as server:
        print(f'Character Studio   http://127.0.0.1:{args.port}/',flush=True)
        server.serve_forever()
