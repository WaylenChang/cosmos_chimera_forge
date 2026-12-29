"""Cull ray nodes by the original padded webbing contact window."""
import base64
import perf329
import perf362
import perf365
import subprocess
from perf329 import release,here

room=release.BASE/'perf367'
port=19177


def compile_cloth():
    exports='__stack_pointer project102 refit101 bind102 query raster field104 query367 counts367'.split()
    opts=['--no-entry','--import-memory','--shared-memory','--initial-memory=100663296','--max-memory=100663296']
    subprocess.run([release.BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-ffp-contract=off','-matomics','-mbulk-memory',
                    '-Wl,'+','.join(opts+['--export='+x for x in exports]),
                    '-o',room/'query367.wasm',here/'query367.c'],check=True)
    return perf362.compile_cloth(room,perf365.panel)


def transform(source,binary,room=room):
    src=perf365.transform(source,binary,room)
    start=src.index('window.chest102=(()=>')
    a=src.index("atob('",start)+6
    b=src.index("')",a)
    original=base64.b64decode(src[a:b])
    release.require(original.startswith(b'\0asm'),'Chest module')
    src=src[:a]+base64.b64encode((room/'query367.wasm').read_bytes()).decode()+src[b:]
    old='query(v,o,n,skip,d){return k.query(v.x,v.y,v.z,o.x,o.y,o.z,n.x,n.y,n.z,+skip,d)},'
    release.require(src.count(old)==1,'Ray method')
    return src.replace(old,"""query(v,o,n,skip,d){
   const args=[v.x,v.y,v.z,o.x,o.y,o.z,n.x,n.y,n.z,+skip,d];
   if(window.baseline329)return k.query(...args);
   const value=k.query367(...args);
   if(window.verify367&&!Object.is(value,k.query(...args)))throw Error('Webbing distance changed');
   stats.rays367=(stats.rays367||0)+1;
   stats.rejected367=k.counts367(1)>>>0;
   return value;
  },""")


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
