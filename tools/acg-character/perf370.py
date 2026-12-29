"""Use a separate 65,536-face arena for the full moving thigh surface."""
import base64
import subprocess
import perf329
import perf362
import perf365
import perf368
from perf329 import release,here

room=release.BASE/'perf370'
port=19180


def compile_cloth(room=room,panel=perf365.panel,source=here/'weave342.c'):
    subprocess.run([release.BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-ffp-contract=off','-fno-builtin',
                    '-Wl,--no-entry,--export=limit370,--export=buf365,--export=refit365,--export=check365',
                    '-o',room/'thigh370.wasm',here/'thigh370.c'],check=True)
    return perf362.compile_cloth(room,panel=panel,source=source)


def transform(source,binary,room=room):
    src=perf368.transform(source,binary,room)
    a=src.index('function thigh301(view){')
    b=src.index('function mount314(',a)
    part=src[a:b]
    release.require(part.count('points.size>32768||rows.length>32768')==1,'Thigh guard')
    part=part.replace('points.size>32768||rows.length>32768',
                      'points.size>leg370.limit370()||rows.length>leg370.limit370()')
    part=part.replace('cloth331.','leg370.').replace('ready368=true;stats368.builds++;',
        'ready368=true;stats368.builds++;stats368.bodyTriangles+=rows.length;stats368.bodyPoints+=points.size;')
    part=part.replace('window.thighStats368??={builds:0','window.thighStats368??={bodyTriangles:0,bodyPoints:0,builds:0')
    wasm=base64.b64encode((room/'thigh370.wasm').read_bytes()).decode()
    return src[:a]+"const leg370=new WebAssembly.Instance(new WebAssembly.Module(Uint8Array.from(atob('"+wasm+"'),c=>c.charCodeAt(0)))).exports;\n"+part+src[b:]


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
