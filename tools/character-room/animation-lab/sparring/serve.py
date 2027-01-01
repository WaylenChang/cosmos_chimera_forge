"""Read-only loopback companion for the existing 19829 Animation Lab."""
import argparse
import json
import mimetypes
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OUT=ROOT/'.local/sparring-0101'
FIXED={'/':HERE/'index.html','/stage.js':HERE/'stage.js','/exchange.js':HERE/'exchange.js',
       '/stage.css':HERE/'stage.css','/three.js':ROOT/'vendor/three.min.js','/loader.js':ROOT/'vendor/GLTFLoader.js',
       '/status':OUT/'progress.log','/review.json':OUT/'review.json','/audit.json':OUT/'audit.json'}
def locate(route):
    if route in FIXED:return FIXED[route]
    if re.fullmatch(r'/(A|B|library|video)/([a-zA-Z0-9_-]+\.glb|manifest\.json)',route):
        return OUT/route[1:]
    if re.fullmatch('/film/[a-zA-Z0-9_-]+.mp4',route):
        catalog=json.loads((OUT/'video/manifest.json').read_bytes())
        if Path(route).stem in {r['key'] for r in catalog['rows']}:
            return ROOT/'.local/pose-lab'/Path(route).name

class Lab(BaseHTTPRequestHandler):
    def do_GET(self):
        p=locate(urlsplit(self.path).path)
        if not p or not p.is_file():return self.send_error(404)
        size=p.stat().st_size
        start,end=0,size-1
        m=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers.get('Range',''))
        if m:
            start=int(m[1]);end=min(int(m[2] or end),end)
            if not 0<=start<=end:return self.send_error(416)
        self.send_response(206 if m else 200)
        if m:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
        self.send_header('Accept-Ranges','bytes')
        self.send_header('Content-Type', {'.js':'text/javascript','.log':'text/plain; charset=utf-8',
                          '.glb':'model/gltf-binary'}.get(p.suffix,mimetypes.guess_type(p.name)[0] or 'application/octet-stream'))
        self.send_header('Content-Length',str(end-start+1))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        try:
            with p.open('rb') as f:
                f.seek(start);self.wfile.write(f.read(end-start+1))
        except (ConnectionResetError,BrokenPipeError,ConnectionAbortedError):
            pass
    def log_message(self,*args):pass

if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',19830),Lab) as server:
        print('http://127.0.0.1:19830/',flush=True)
        server.serve_forever()

