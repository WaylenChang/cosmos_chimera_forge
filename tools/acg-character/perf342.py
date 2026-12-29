"""Move the initial routed yarn solve into the existing sleeve Wasm memory."""
import base64
import subprocess
import perf329
import perf339
import perf341
from perf329 import release,here

room=release.BASE/'perf342'
port=19152


def compile_cloth(room=room,source=here/'weave342.c',panel=perf339.compile_cloth):
    flags=['-msimd128'] if source.name=='weave376.c' else []
    compile_weave(room/'weave342.wasm',source,flags)
    return panel(room)


def compile_weave(target,source,flags,additional=''):
    exports='buffer area176 balance modes177 redistribute179 pattern177 spread177 coupled182 pathBuffer207 pair207 wallBuffer225 wallSolve225 pattern342 weave342'+additional
    subprocess.run([release.BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
        '-nostdlib','-O3',*flags,'-ffp-contract=off','-fno-builtin','-I',release.DEST,
        '-Wl,--no-entry,--export='+',--export='.join(exports.split()),
        '-o',target,source],check=True)


def transform(source,binary,room=room):
    src=perf341.transform(source,binary)
    start=src.index('function weave158(',src.index('function worker335('))
    end=src.index(' const fixed=',start) if ' const fixed=' in src[start:] else len(src)
    a=src.index('atob("',start)+6
    b=src.index('"',a)
    release.require(base64.b64decode(src[a:b])==(release.DEST/'weave.wasm').read_bytes(),'Weave module drift')
    kernel=base64.b64encode((room/'weave342.wasm').read_bytes()).decode()
    body=src[start:a]+kernel+src[b:end]
    body=body.replace('api.pattern177(f);','api.pattern342(f);api.pattern177(f);',1)
    i=body.index('  for(let k=0;k<7;k++){\n   soften160();')
    j=body.index(' };',i)
    body=body[:i]+'  balance169(api.weave342);\n'+body[j:]
    return src[:start]+body+src[end:]


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
