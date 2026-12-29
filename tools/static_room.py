"""Loopback only. Reuse the existing room without altering its default candidates."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import json
import os
import character_room as room
import room_combos

art = room.root / 'Art/_incoming/astraArt18'
release_room = room.root / 'Art/_incoming/release-room'
motion40b = room.root / 'Art/_incoming/current/pass40b'


def release_resources():
    # The archived room keeps its own routing. This server uses a frozen copy.
    manifest = json.loads((room.root / 'tools/character-room/release-resources.json').read_text(encoding='utf8'))
    files = {'/' + name: room.root / name for name in
             ('vendor/three.min.js', 'vendor/GLTFLoader.js', 'catalog.js', 'character-style05.js')}
    files.update({'/' + name: room.root / 'tools/character-room' / name
                  for name in ('room.js', 'room.css', 'hair.js')})
    for url, item in manifest.items():
        if not url.startswith('/'):
            continue
        path = (release_room / item['path']).resolve()
        if not path.is_relative_to(release_room.resolve()) or not path.is_file():
            raise RuntimeError(f'Invalid release room resource: {url}')
        files[url] = path
    for role in room.roles:
        for lod in ('', '_LOD1'):
            name = role + lod + '.glb'
            path = motion40b / role / 'candidate' / ('chr_protagonist_' + name)
            if not path.is_file():
                raise RuntimeError(f'Missing 40b model: {path}')
            files['/' + name] = path
    files.update({'/walk40b.js': motion40b / 'yeh_chengxi/walk.js',
                  '/stride.js': motion40b / 'stride.js',
                  '/shoulder40.js': motion40b / 'shoulder.js'})
    return files


room.resources = release_resources
room.here = release_room
room.show = release_room / 'show'
class Preview(BaseHTTPRequestHandler):
    def _is_loopback(self):
        return self.client_address[0]=='127.0.0.1'

    def do_POST(self):
        if self.path == room_combos.ROUTE:
            return room_combos.respond(self)
        self.send_error(404)

    def do_GET(self):
        if self.path == room_combos.ROUTE:
            return room_combos.respond(self)
        path=urlparse(self.path).path
        if path=='/__local_review__/character-candidates':
            items=[]
            for role in room.roles:
                subject='chr_protagonist_'+role
                for version in ('astra_fit','astra_art'):
                    name=role+'-'+version+'.glb'
                    if self.server.room_overrides['/'+name].is_file():
                        items.append(dict(subject=subject,version=version,path=name,
                            references=[dict(path=url[1:]) for url in self.server.room_overrides
                                        if url.startswith('/'+subject+'_') and url.endswith('.png')]))
            body=json.dumps(dict(candidates=items,workbench=False)).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path=='/':
            role='yeh_chengxi'
            self.send_response(302)
            self.send_header('Location',f'/character-skill-demo.html?character=chr_protagonist_{role}&version=local:chr_protagonist_{role}:astra_fit')
            self.end_headers()
        elif not room.serve(self):
            self.send_error(404)

if __name__=='__main__':
    files={'/studio.js':room.root/'tools/character-room/studio.js'}
    props=art/'fitting/props'
    files['/shared/tools.json']=props/'tools.json'
    for prop in props.glob('tryon_action_*.glb'):
        files['/shared/'+prop.name]=prop
    for role in room.roles:
        files['/'+role+'-astra_fit.glb']=art/'fitting'/(role+'.glb')
        files['/'+role+'-astra_art.glb']=art/role/'final.glb'
        for pic in (art/role/'refs').glob('*.png'):
            files['/'+pic.name]=pic
    with ThreadingHTTPServer(('127.0.0.1', int(os.environ.get('RELEASE_ROOM_PORT', '18343'))),Preview) as server:
        server.room_revision='40b'
        server.room_layers=['walk40b','stride','shoulder40','studio']
        server.room_overrides=files
        server.serve_forever()
