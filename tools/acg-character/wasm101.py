"""Build a live-only study from the verified 99 room."""
import base64
import hashlib
import shutil
import subprocess
import sys
import wasm97
from wasm98 import BASE, ROLES, HERE

SRC=BASE/'rain82perf99'
DST=BASE/'rain82perf101'


def compile_kernel(name, exports, shared=False):
    flags=['-matomics','-mbulk-memory'] if shared else []
    options=['--no-entry']+['--export='+s for s in exports.split()]
    if shared:
        options+=['--shared-memory','--import-memory','--initial-memory=33554432','--max-memory=33554432']
    out=DST/(name+'.wasm')
    subprocess.run([BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-ffp-contract=off',*flags,'-Wl,'+','.join(options),
                    '-o',out,HERE/(name+'.c')],check=True)
    return base64.b64encode(out.read_bytes()).decode()


def build():
    src=(SRC/'studio.js').read_bytes()
    if hashlib.sha256(src).hexdigest()!='dcfbd0bcde716e307bf4e91faf24c20f743318681b1f6cfa45bffaa36c79cd7f':
        raise ValueError('Unexpected 99 control')
    DST.mkdir(exist_ok=True)
    for role in ROLES:
        f=role+'.glb'
        if not (DST/f).exists():
            shutil.copyfile(SRC/f,DST/f)
        if (SRC/f).read_bytes()!=(DST/f).read_bytes():
            raise ValueError(f)
    hierarchy=compile_kernel('hierarchy101','pack sleeve solve refit101 query raster __heap_base')
    vertex=compile_kernel('batch101','__stack_pointer dispatch strain relax101',True)
    text=src.decode()
    def patch(a,b):
        nonlocal text
        if text.count(a)!=1:
            raise ValueError(a)
        text=text.replace(a,b)
    def span(start,end,value):
        i=text.index(start)
        patch(text[i:text.index(end,i)],value)
    for key,encoded in [('window.physics97=(()=>',hierarchy),('window.batch98=(()=>',vertex)]:
        start=text.index("atob('",text.index(key))+6
        patch(text[start:text.index("'",start)],encoded)
    if text.count('k.refit(')!=2 or text.count('k.work(')!=4:
        raise ValueError('Kernel bindings')
    text=text.replace('k.refit(','k.refit101(').replace('k.work(','k.dispatch(')
    patch('const stats={draw:0,bend:0','const stats={matrix:0,matrixBatches:0,uploads:0,draw:0,bend:0')
    patch("stats[mode===0?'draw'", "stats[mode===101?'matrix':mode===0?'draw'")
    patch('if(Atomics.load(flag,0)!==0||n<2)', 'if(mode===15||Atomics.load(flag,0)!==0||n<2)')
    span(' const lengths=new Int32Array(memory.buffer',' return {stats,data,run,',''' const slots=Array.from({length:4},(_,i)=>{
  const offset=(21+2*i)<<20;
  return {lengths:new Int32Array(memory.buffer,(20<<20)+i*16,4),
          edges:new Float64Array(memory.buffer,offset,1<<18),
          ids:new Uint32Array(memory.buffer,offset,1<<19)};
 });
 let nextSlot=0;
''')
    patch(' return {stats,data,run,',' return {stats,data,run,\n'+(HERE/'accessories101.js').read_text())
    span('   if(last!==groups){','   let j=0;\n   for(const list of [left,right])',
         (HERE/'links101.js').read_text())
    patch('k.tension(ptr,','k.relax101(ptr,')
    span('   if(window.batch98){\n    const {data,run}=window.batch98;', '    for(const {m,p,g} of pieces)if(m.visible){',
         '''   if(window.batch98?.accessories(pieces,matrices,groups94)){
    const data=window.batch98.data;
    let i=0;
''')
    (DST/'studio.js').write_bytes(text.encode())
    (DST/'stage.json').write_text('{"port":18902}')
    (DST/'verify.cjs').write_bytes((SRC/'verify.cjs').read_bytes().replace(b'18900/',b'18902/'))
    subprocess.run(['node','--check',DST/'studio.js'],check=True)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=DST
        wasm97.serve()
    else:
        build()
