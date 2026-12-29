"""Build a separate fixed-step study using Zig 0.14.1 as a C compiler."""
import base64
import hashlib
import subprocess
import sys
import shutil
from pathlib import Path
from stage_strap76 import room, BASE, ROLES

HERE = Path(__file__).resolve().parent
SRC = BASE / 'rain82perf96'
DST = BASE / 'rain82perf97'


def build():
    DST.mkdir(exist_ok=True)
    src = (SRC / 'studio.js').read_bytes()
    if hashlib.sha256(src).hexdigest() != 'f9c35cef475916cd2a702f1232bc082a8f1f390ce46f6bdb70203715e0702e01':
        raise ValueError('Control changed')
    for role in ROLES:
        file = role+'.glb'
        if not (DST/file).exists():
            shutil.copyfile(SRC/file, DST/file)
        if (SRC/file).read_bytes() != (DST/file).read_bytes():
            raise ValueError(file)
    kernel = DST/'kernel.wasm'
    subprocess.run([BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-ffp-contract=off',
                    '-Wl,--no-entry,--export=sleeve,--export=solve,--export=refit,--export=query,--export=raster,--export=__heap_base',
                    '-o',kernel,HERE/'physics97.c'],check=True)
    js = (HERE/'physics97.js').read_text().replace('BINARY97',base64.b64encode(kernel.read_bytes()).decode())
    text = src.decode()
    def patch(a,b):
        nonlocal text
        if text.count(a)!=1:
            raise ValueError(a)
        text=text.replace(a,b)
    patch('   refit(1,0,index);','')
    patch('  let ix,iy,iz;', '  let ix,iy,iz,accelerated97;')
    patch('   ix=1/n.x;', '   if(accelerated97)return window.physics97.query(v,ray.origin,n,skipSleeves,d);\n   ix=1/n.x;')
    patch('   raster95(map,index80,chart,W,H);','''   let pending97=rain&&window.physics97.start(tris,index80,chart,W,H);
   accelerated97=pending97;\n   if(!accelerated97)refit(1,0,tris.length);
   if(!pending97)raster95(map,index80,chart,W,H);''')
    # Stage all six independent profiles before consuming the common seat map.
    patch('   for(const {m,p,g,rows,pad,leather} of bands){',
          '   const deferred97=[];\n   for(const {m,p,g,rows,pad,leather} of bands){')
    patch('    dst.needsUpdate=true;normals94(g);g.computeBoundingSphere();\n   }\n  };\n  if(rain)finalBand86',
          '''    dst.needsUpdate=true;normals94(g);g.computeBoundingSphere();
    };
    if(rain)deferred97.push(complete97);else complete97();
   }
   for(const complete of deferred97)complete();
  };
  if(rain)finalBand86''')
    patch('    contact95(nodes,profile,leather,pad,chart,surface);','''    const complete97=()=>{
    if(pending97){window.physics97.finish(map);pending97=false}
    contact95(nodes,profile,leather,pad,chart,surface);''')
    patch('    resolve95(nodes,count95);','    if(!rain||!window.physics97.solve(nodes,contacts95,count95))resolve95(nodes,count95);')
    patch('   for(let pass=0;pass<5;pass++){\n    for(let j=1;j<=rows;j++){',
          '   if(window.physics97)window.physics97.sleeve(grid,cols,rows,pitch,side,widths96,inverse,pelvis);\n   else for(let pass=0;pass<5;pass++){\n    for(let j=1;j<=rows;j++){')
    (DST/'studio.js').write_bytes((text+'\n;'+js).encode())
    (DST/'stage.json').write_text('{"port":18898}')
    (DST/'verify.cjs').write_bytes((SRC/'verify.cjs').read_bytes().replace(b'18897/',b'18898/'))
    subprocess.run(['node','--check',DST/'studio.js'],check=True)


def serve():
    server=room(DST)
    class Isolated(server.RequestHandlerClass):
        def end_headers(self):
            self.send_header('Cross-Origin-Opener-Policy','same-origin')
            self.send_header('Cross-Origin-Embedder-Policy','require-corp')
            super().end_headers()
    server.RequestHandlerClass=Isolated
    original=BASE/'hang61fit63c'
    for p in [*original.glob('*.bin'),original/'original.json']:
        server.room_overrides['/'+p.name]=p
    server.serve_forever()


if __name__=='__main__':
    serve() if '--serve' in sys.argv else build()
