"""Extend 98 with streamed garment projection in the shoulder kernel."""
from wasm98 import HERE, BASE, ROLES
import wasm97
import hashlib
import base64
import subprocess
import sys
import shutil

SRC=BASE/'rain82perf98'
DST=BASE/'rain82perf99'


def build():
    DST.mkdir(exist_ok=True)
    for role in ROLES:
        file=role+'.glb'
        if not (DST/file).exists():
            shutil.copyfile(SRC/file,DST/file)
        if (SRC/file).read_bytes()!=(DST/file).read_bytes():
            raise ValueError(file)
    binary=DST/'pack.wasm'
    subprocess.run([BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-ffp-contract=off',
                    '-Wl,--no-entry,--export=pack,--export=sleeve,--export=solve,--export=refit,--export=query,--export=raster,--export=__heap_base',
                    '-o',binary,HERE/'pack99.c'],check=True)
    text=(SRC/'studio.js').read_text(encoding='utf8')
    if hashlib.sha256((SRC/'studio.js').read_bytes()).hexdigest()!='1e43262f8415cf8e49b3a41c9b4d4947895bf404c0f5f9eaf1849ef6e524cc4c':
        raise ValueError('Unexpected 98 player')
    start=text.index('window.physics97=(()=>')
    end=text.index('// One shared arena',start)
    kernel=(HERE/'physics97.js').read_text().replace('BINARY97',base64.b64encode(binary.read_bytes()).decode())
    kernel=kernel.replace('new WebAssembly.Instance(module)','new WebAssembly.Instance(module,{env:{angle:Math.atan2,hypot2:Math.hypot}})')
    kernel=kernel.replace('k.memory.grow(384)','k.memory.grow(656)')
    kernel=kernel.replace('  start(tris', (HERE/'pack99.js').read_text()+'\n  start(tris')
    text=text[:start]+kernel+'\n;'+text[end:]
    def patch(a,b):
        nonlocal text
        if text.count(a)!=1:
            raise ValueError(a)
        text=text.replace(a,b)
    patch('   index95(projected95);','''   const packed99=rain&&window.physics97.prepare(cloth,projected95,frame,name);
   if(!packed99)index95(projected95);''')
    patch('let pending97=rain&&window.physics97.start','let pending97=packed99||rain&&window.physics97.start')
    (DST/'studio.js').write_bytes(text.encode())
    (DST/'verify.cjs').write_bytes((SRC/'verify.cjs').read_bytes().replace(b'18899/',b'18900/'))
    (DST/'stage.json').write_text('{"port":18900}')
    subprocess.run(['node','--check',DST/'studio.js'],check=True)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=DST
        wasm97.serve()
    else:
        build()
