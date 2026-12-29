"""Overlap chest projection, refit and rasterization with the same tick's skirt."""
from wasm101 import DST as SRC, HERE, BASE, ROLES
import wasm97
import base64
import hashlib
import subprocess
import shutil
import sys

DST=BASE/'rain82perf102'


def build():
    src=(SRC/'studio.js').read_bytes()
    if hashlib.sha256(src).hexdigest()!='f371492a95bd33bd311e358ec8bb18a1a96cd471661585d7d250014f27118b50':
        raise ValueError('Unexpected 101 control')
    DST.mkdir(exist_ok=True)
    for role in ROLES:
        f=role+'.glb'
        if not (DST/f).exists():
            shutil.copyfile(SRC/f,DST/f)
        if (SRC/f).read_bytes()!=(DST/f).read_bytes():
            raise ValueError(f)
    out=DST/'chest102.wasm'
    exports='__stack_pointer project102 refit101 bind102 query raster'.split()
    options=['--no-entry','--import-memory','--shared-memory','--initial-memory=67108864','--max-memory=67108864']
    options+=['--export='+x for x in exports]
    subprocess.run([BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-ffp-contract=off','-matomics','-mbulk-memory','-Wl,'+','.join(options),
                    '-o',out,HERE/'chest102.c'],check=True)
    text=src.decode()
    def patch(a,b):
        nonlocal text
        if text.count(a)!=1:
            raise ValueError(a)
        text=text.replace(a,b)
    patch('let ix,iy,iz,accelerated97;', 'let ix,iy,iz,accelerated97,parallel102;')
    patch('if(accelerated97)return window.physics97.query', 'if(accelerated97)return (parallel102||window.physics97).query')
    patch('press56?.();finalBand86?.(dt)', 'if(finalBand86)finalBand86(dt,press56);else press56?.()')
    patch('const fitBand86=dt=>{','const fitBand86=(dt,skirt)=>{')
    patch('if(!bands.some(o=>o.m.visible)){previous75.clear();return}',
          'if(!bands.some(o=>o.m.visible)){if(rain)skirt?.();previous75.clear();return}')
    patch('   const packed99=rain&&window.physics97.prepare', '''   parallel102=rain&&window.chest102?.start(cloth,projected95,frame,name)?window.chest102:null;
   if(rain)skirt?.();
   if(parallel102)parallel102.ready();
   const packed99=parallel102||rain&&window.physics97.prepare''')
    patch('if(pending97){window.physics97.finish(map);','if(pending97){(parallel102||window.physics97).finish(map);')
    script=(HERE/'chest102.js').read_text().replace('CHEST102',base64.b64encode(out.read_bytes()).decode())
    (DST/'studio.js').write_bytes((text+'\n;'+script).encode())
    (DST/'stage.json').write_text('{"port":18903}')
    (DST/'verify.cjs').write_bytes((SRC/'verify.cjs').read_bytes().replace(b'18902/',b'18903/'))
    subprocess.run(['node','--check',DST/'studio.js'],check=True)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=DST
        wasm97.serve()
    else:
        build()
