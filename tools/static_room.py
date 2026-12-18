"""Loopback only. Reuse the existing room without altering its default candidates."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import json
import character_room as room

art = room.root / 'Art/_incoming/astraArt18'
class Preview(BaseHTTPRequestHandler):
    def _is_loopback(self):
        return self.client_address[0]=='127.0.0.1'

    def do_GET(self):
        path=urlparse(self.path).path
        if path=='/__local_review__/character-candidates':
            items=[]
            for role in room.roles:
                subject='chr_protagonist_'+role
                for version in ('astra_fit','astra_art'):
                    name=role+'-'+version+'.glb'
                    if self.server.room_overrides['/'+name].is_file():
                        items.append(dict(subject=subject,version=version,path=name,
                            references=[dict(path=subject+'_01_portrait_'+angle+'.png') for angle in ('front','3quarter','side','back')]))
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
    with ThreadingHTTPServer(('127.0.0.1',18343),Preview) as server:
        server.room_layers=['studio']
        server.room_overrides=files
        server.serve_forever()
