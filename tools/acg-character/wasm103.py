"""Run body matrices alongside sleeve preparation on the exact 101 control."""
from wasm101 import DST as SRC, HERE, BASE, ROLES
import wasm97
import base64
import hashlib
import subprocess
import shutil
import sys

DST=BASE/'rain82perf103'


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
    out=DST/'body103.wasm'
    options=['--no-entry','--import-memory','--shared-memory','--initial-memory=33554432','--max-memory=33554432','--export=__stack_pointer','--export=body103']
    subprocess.run([BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-ffp-contract=off','-matomics','-mbulk-memory','-Wl,'+','.join(options),
                    '-o',out,HERE/'body103.c'],check=True)
    text=src.decode()
    def patch(a,b):
        nonlocal text
        if text.count(a)!=1:
            raise ValueError(a)
        text=text.replace(a,b)
    patch(' const batch=window.batch98;', ''' if(view.defer96&&view.fabric26&&window.body103?.start(view,mat))return;
 const batch=window.batch98;''')
    patch(' state.tailor.finish(elapsed);',' view.join103?.();\n state.tailor.finish(elapsed);')
    script=(HERE/'body103.js').read_text().replace('BODY103',base64.b64encode(out.read_bytes()).decode())
    (DST/'studio.js').write_bytes((text+'\n;'+script).encode())
    (DST/'stage.json').write_text('{"port":18904}')
    (DST/'verify.cjs').write_bytes((SRC/'verify.cjs').read_bytes().replace(b'18902/',b'18904/'))
    subprocess.run(['node','--check',DST/'studio.js'],check=True)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=DST
        wasm97.serve()
    else:
        build()
