"""Overlap chest projection, refit and rasterization with the same tick's skirt."""
from wasm103 import DST as SRC, HERE, BASE, ROLES
import wasm97
import base64
import hashlib
import subprocess
import shutil
import sys

DST=BASE/'rain82perf104'


def build():
    src=(SRC/'studio.js').read_bytes()
    if hashlib.sha256(src).hexdigest()!='e5e8d1b778347406c9cfe41f406155663a7019385f4b22abd790fbe93c0e395f':
        raise ValueError('Unexpected 103 control')
    DST.mkdir(exist_ok=True)
    for role in ROLES:
        f=role+'.glb'
        if not (DST/f).exists():
            shutil.copyfile(SRC/f,DST/f)
        if (SRC/f).read_bytes()!=(DST/f).read_bytes():
            raise ValueError(f)
    out=DST/'chest104.wasm'
    exports='__stack_pointer project102 refit101 bind102 query raster field104'.split()
    options=['--no-entry','--import-memory','--shared-memory','--initial-memory=100663296','--max-memory=100663296']
    options+=['--export='+x for x in exports]
    subprocess.run([BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                    '-nostdlib','-O3','-ffp-contract=off','-matomics','-mbulk-memory','-Wl,'+','.join(options),
                    '-o',out,HERE/'chest104.c'],check=True)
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
    patch('  for(const i of ids){\n   body.boneTransform(i,q.fromBufferAttribute(p,i)).applyMatrix4(map);',
          '''  if(window.chest102?.field(field,body,map,bones,ids,arm,side,false))return;
  for(const i of ids){
   body.boneTransform(i,q.fromBufferAttribute(p,i)).applyMatrix4(map);''')
    patch('  for(let i=0;i<p.count;i+=2){\n   mesh.boneTransform(i,q.fromBufferAttribute(p,i)).applyMatrix4(transform);',
          '''  if(mesh.skeleton===skin&&window.chest102?.field(lining,mesh,transform,bones,null,false,side,true))return;
  for(let i=0;i<p.count;i+=2){
   mesh.boneTransform(i,q.fromBufferAttribute(p,i)).applyMatrix4(transform);''')
    patch(' let timer=null;',''' let timer=null;
 const wake104=new MessageChannel();
 let token104=0;
 wake104.port1.onmessage=({data})=>{
  if(data===token104&&timer===-1)schedule();
 };''')
    patch('  if(timer!==null)clearTimeout(timer);','  token104++;if(timer!==null&&timer!==-1)clearTimeout(timer);')
    patch('  timer=setTimeout(schedule,Math.min(34,wait));','''  if(wait===0){timer=-1;wake104.port2.postMessage(++token104)}
  else timer=setTimeout(schedule,Math.min(34,wait));''')
    script=(HERE/'chest104.js').read_text().replace('CHEST102',base64.b64encode(out.read_bytes()).decode())
    (DST/'studio.js').write_bytes((text+'\n;'+script).encode())
    (DST/'stage.json').write_text('{"port":18905}')
    (DST/'verify.cjs').write_bytes((SRC/'verify.cjs').read_bytes().replace(b'18904/',b'18905/'))
    subprocess.run(['node','--check',DST/'studio.js'],check=True)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=DST
        wasm97.serve()
    else:
        build()
