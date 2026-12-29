"""Capture input to the coupled strip solver without changing the running player."""
from cloth307 import room,publish,digest,wasm97,change
from lower289 import capture
from report292 import read
from tempfile import TemporaryDirectory
from pathlib import Path
import threading,json,gzip,shutil


def record(clip,step):
    with TemporaryDirectory(dir=room.parent) as tmp:
        folder=Path(tmp)
        code=(room/'studio.js').read_text(encoding='utf8')
        assert digest(room/'studio.js')=='d7eb19226743d6aedd7cd3dedab61248e016c7ccd9555d54720b959f22f80e25'
        marker='  let active=panels;'
        code=change(code,marker,'''  if(window.record308)window.yarns308=Object.fromEntries(panels.map(s=>[s.t.m.name,
   [s.world.map(v=>v.toArray()),s.guide.map(v=>v.toArray())]]));
'''+marker)
        for f in ('weave.c','weave.wasm'):shutil.copyfile(room/f,folder/f)
        publish(room,folder,code,19107,19208)
        server=wasm97.room(folder)
        original=wasm97.BASE/'hang61fit63c'
        for p in [*original.glob('*.bin'),original/'original.json']:
            server.room_overrides['/'+p.name]=p
        class Isolated(server.RequestHandlerClass):
            def end_headers(self):
                self.send_header('Cross-Origin-Opener-Policy','same-origin')
                self.send_header('Cross-Origin-Embedder-Policy','require-corp')
                super().end_headers()
            def log_message(self,*args):pass
        server.RequestHandlerClass=Isolated
        worker=threading.Thread(target=server.serve_forever,daemon=True)
        worker.start()
        try:
            s=capture(folder,clip,(step,),probe=True,trace=True)['results'][0]
            d=read(room,clip)
            ref=next(row for row in d['results'] if row['j']==step)
            assert ref['walls']==s['walls'] and set(s['yarns'])==set(d['cuts'])
            dest=room/'lower289'/clip/f'input{step}.json.gz'
            dest.write_bytes(gzip.compress(json.dumps({k:s[k] for k in ('skin','yarns')},separators=(',',':')).encode()))
            print(len(s['yarns']),dest.stat().st_size)
        finally:
            server.shutdown();worker.join();server.server_close()


if __name__=='__main__':record('chr_interact_pickup',9)
