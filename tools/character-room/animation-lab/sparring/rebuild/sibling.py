"""Read-only sibling. Keep 19830 and both archived banks unchanged."""
from pathlib import Path
import sys,re,json,argparse,hashlib
from urllib.parse import urlsplit
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import serve as base
from http.server import ThreadingHTTPServer
OLD=base.OUT
OUT=OLD.parent/'rebuild40'
lookup=base.locate
LIB=HERE.parent.parent
CACHE=base.ROOT/'.local/pose-lab'

def catalog():
    rows=json.loads((LIB/'sources.json').read_bytes())
    films={}
    for key,row in rows.items():
        if not re.fullmatch('[a-zA-Z0-9_-]+',key) or not (CACHE/(key+'.mp4')).is_file():continue
        meta=row[6] if len(row)>6 else {}
        films[key]=dict(title=row[0],url=row[1],duration=row[4],game=meta.get('game',''),
            action=meta.get('reviewAction') or meta.get('partialAction'),note=meta.get('note',''),
            cut=meta.get('reviewRange'),origin=meta.get('sourceStart'))
    ready=CACHE/'youtube/ready.json'
    if ready.is_file():
        for code,item in json.loads(ready.read_bytes()).items():
            key=item['key']
            if not re.fullmatch('yt_[a-zA-Z0-9_-]+',key) or not (CACHE/(key+'.mp4')).is_file():continue
            if not re.fullmatch(r'@[A-Za-z0-9_-]+(?:&t=\d+s)?',code):continue
            films[key]=dict(title='YouTube · '+code[1:].split('&')[0],code=code[1:],
                url='https://www.youtube.com/watch?v='+code[1:],duration=item['duration'],game='YouTube')
    return films

def find(route):
    if route=='/references.js':return HERE/'references.js'
    if route=='/matches.js':return LIB/'matches.js'
    if route.startswith('/reference/') and route.endswith('.mp4') and route[11:-4] in FILMS:
        return CACHE/route[11:]
    if route.startswith('/donor/') and route.endswith('.glb') and route[7:-4] in GROUPS:
        return OUT/'sources'/route[7:]
    if route in ('/','/versions.js','/compare','/compare.js','/review.css','/exchange.js'):
        return HERE/({'/':'index.html','/compare':'compare.html'}.get(route,route[1:]))
    if route in ('/status','/checks.json','/sources.json','/coverage.json','/legacy.json'):
        return OUT/('progress.log' if route=='/status' else route[1:])
    if re.fullmatch(r'/(old)?[AB]/([a-zA-Z0-9_-]+\.glb|manifest\.json)',route):
        return OLD/route[4:] if route.startswith('/old') else OUT/route[1:]
    return lookup(route)
class Room(base.Lab):
    def do_GET(self):
        if urlsplit(self.path).path!='/reference.json':
            return super().do_GET()
        self.send_response(200)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(PAYLOAD)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        try:self.wfile.write(PAYLOAD)
        except (BrokenPipeError,ConnectionResetError):pass

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=19831)
    port=p.parse_args().port
    FILMS=catalog()
    pins=json.loads((OUT/'sources.json').read_bytes())
    GROUPS=set()
    for group,row in pins.items():
        if not re.fullmatch('[a-zA-Z0-9_-]+',group):continue
        path=OUT/'sources'/(group+'.glb')
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']:GROUPS.add(group)
    source=json.loads((OUT/'mapping.json').read_bytes())
    inputs={key:dict(clips=[dict(name=s['clip'],group=Path(s['file']).stem,duration=s['seconds'])
              for s in entry['segments'][:-1]],mirror=entry['match']['mirror'])
              for key,entry in source.items() if entry['match']['clip'] in ('attack','follow','guard','block','parry','evade')}
    PAYLOAD=json.dumps(dict(films=FILMS,inputs=inputs,available=sorted(GROUPS)),ensure_ascii=False).encode('utf8')

    base.locate=find
    with ThreadingHTTPServer(('127.0.0.1',port),Room) as server:
        print(f'http://127.0.0.1:{port}/ {len(FILMS)} films, {len(inputs)} takes',flush=True)
        server.serve_forever()

