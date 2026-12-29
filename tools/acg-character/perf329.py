"""Build a release-derived strict binary64 cloth player in a private sibling."""
import base64
import json
import subprocess
import sys
from pathlib import Path
from perf328 import optimize, release

room = release.BASE / 'perf329'
port = 19139
here = Path(__file__).resolve().parent


def compile_strip(room=room, source='strip329.c', exports=''):
    binary = room / 'strip329.wasm'
    subprocess.run([release.BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-ffp-contract=off','-fno-builtin',
                    '-Wl,--no-entry,--export=capacity,--export=buffer,--export=solve'+exports,
                    '-o',binary,here/source],check=True)
    return base64.b64encode(binary.read_bytes()).decode()


def transform(source, binary):
    src = optimize(source)
    i = src.index(' function strip291(')
    j = src.index(' function precondition291(',i)
    original = src[i:j]
    loop = original[original.index('  for(let row='):original.index('   // A folded path')]
    kernel = """ const strip329=new WebAssembly.Instance(new WebAssembly.Module(
  Uint8Array.from(atob('BINARY'),c=>c.charCodeAt(0)))).exports;
 const row329=new Float64Array(strip329.memory.buffer,strip329.buffer(),strip329.capacity()*8);
 const stats329={jobs:0,fallback:0};
 window.stripStats329=stats329;
 function strip291(group,closed,passes){
  const count=group.reduce((sum,s)=>sum+s.width,0);
  if(count>strip329.capacity()||count===0){
   stats329.fallback++;
   return originalStrip329(group,closed,passes);
  }
  const pos=[],prev=[],len=[],pitch=[],d=new V(),scratch=new V();
""" + loop.replace('shift[z]','scratch') + """
   for(let i=0;i<count;i++){
    const k=i*8;
    pos[i].toArray(row329,k);
    prev[i].toArray(row329,k+3);
    row329[k+6]=pitch[i];
    row329[k+7]=len[i];
   }
   strip329.solve(count,+closed,passes,group[0].tension301??1);
   stats329.jobs++;
   for(let i=0;i<count;i++)pos[i].fromArray(row329,i*8);
  }
 }
"""
    return src[:i]+kernel.replace('BINARY',binary)+original.replace('function strip291(', 'function originalStrip329(')+src[j:]


def build(room,port,transform,compile_strip):
    release.verify()
    if not room.exists():
        room.mkdir()
        release.build(room)
        release.verify(room)
    serving = '--serve' in sys.argv
    if serving:
        binary = base64.b64encode((room/'strip329.wasm').read_bytes()).decode()
    else:
        binary = compile_strip()
    for name in release.MANIFEST['inputs']:
        original = (release.DEST/name).read_bytes()
        data = original
        if name=='studio.js':
            data = transform(original.decode(),binary).encode()
        if name=='verify.cjs':
            data = release.replace_once(original, ':19136/', f':{port}/')
        path = room/name
        if path.read_bytes()!=data:
            release.require(not serving and path.read_bytes()==original,name)
            path.write_bytes(data)
    stage=room/'stage.json'
    if serving:
        release.require(json.loads(stage.read_bytes())==dict(port=port),'Port mismatch')
        release.amemori_room.serve(room,release.MANIFEST,release.ENTRY)
    else:
        stage.write_text(json.dumps(dict(port=port)))


if __name__=='__main__':
    build(room,port,transform,compile_strip)
