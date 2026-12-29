"""Pair only contiguous hip field samples in the current chest module."""
import base64
import subprocess
import perf329
import perf389
import perf392
from perf329 import release,here

room=release.BASE/'perf404'
port=19214


def compile_cloth():
    path=room/'field404.c'
    field=(here/'chest104.c').read_text()
    hook='  for(int row=top;row<=bottom;row++){'
    release.require(field.count(hook)==1,'Field loop')
    extra=field[field.index('void field104('):].replace('void field104(','void field404(')
    extra=extra.replace(hook,"""  if(!arm&&!lining&&l>=0&&right<W&&right==l+7){
   rows404(field,l,top,bottom,u,v,r);
   continue;
  }
"""+hook)
    path.write_text('#include "chest104.c"\n#include "field404.h"\n'+extra)
    exports='__stack_pointer project102 refit101 bind102 query raster field104 field404'.split()
    opts=['--no-entry','--import-memory','--shared-memory','--initial-memory=100663296','--max-memory=100663296']
    subprocess.run([release.BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-ffp-contract=off','-matomics','-mbulk-memory','-I',here,
                    '-msimd128','-fno-vectorize','-fno-slp-vectorize',
                    '-Wl,'+','.join(opts+['--export='+x for x in exports]),
                    '-o',room/'field404.wasm',path],check=True)
    return perf389.compile_cloth(room,perf392.panel)


def transform(source,binary):
    src=perf392.transform(source,binary,room)
    start=src.index('window.chest102=(()=>')
    a=src.index("atob('",start)+6
    b=src.index("')",a)
    release.require(base64.b64decode(src[a:b]).startswith(b'\0asm'),'Chest module')
    src=src[:a]+base64.b64encode((room/'field404.wasm').read_bytes()).decode()+src[b:]
    release.require(src.count('k.field104(64*mb,')==1,'Field entry')
    return src.replace('k.field104(64*mb,','(window.baseline329?k.field104:k.field404)(64*mb,')


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
