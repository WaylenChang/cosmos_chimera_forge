"""Use current-tick work to hide chest latency. No cached poses."""
import hashlib
import shutil
import subprocess
import sys
import wasm97
from wasm104 import BASE, ROLES, HERE, DST as SRC

DST=BASE/'rain82perf105'


def build():
    src=(SRC/'studio.js').read_bytes()
    if hashlib.sha256(src).hexdigest()!='d985b75d0510ac0fad3af090f0a48879a5993b2fb8cb6ede3f4e8c583f6261b1':
        raise ValueError('Unexpected 104 control')
    DST.mkdir(exist_ok=True)
    for role in ROLES:
        f=role+'.glb'
        if not (DST/f).exists():
            shutil.copyfile(SRC/f,DST/f)
        if (SRC/f).read_bytes()!=(DST/f).read_bytes():
            raise ValueError(f)
    text=src.decode()
    def patch(a,b):
        nonlocal text
        if text.count(a)!=1:
            raise ValueError(a)
        text=text.replace(a,b)
    patch(' view.join103?.();\n state.tailor.finish(elapsed);\n if(view.defer96)view.draw96=state.swing85;',
          ''' view.drawn105=false;
 state.tailor.finish(elapsed);
 if(view.defer96)view.draw96=view.drawn105?null:state.swing85;''')
    patch('   torso73.update();','   view.join103?.();\n   torso73.update();')
    patch('for(const f of sleeveFinishes)f();if(finalBand86)', 'for(const f of sleeveFinishes)f();view.join103?.();if(finalBand86)')
    patch('   if(parallel102)parallel102.ready();','''   // All collision inputs have been copied. These ornaments do not
   // include webbing or trim. Their springs already advanced this tick.
   if(parallel102&&view.defer96&&view.fabric26?.swing85){
    view.fabric26.swing85.draw();
    view.drawn105=true;
   }''')
    patch('   const deferred97=[];','   const deferred97=[],profiles105=[];')
    patch('    for(const [j,row] of profile.entries()){\n     if(!row.blend)continue;',
          '''    const resolve105=()=>{
    for(const [j,row] of profile.entries()){
     if(!row.blend)continue;''')
    patch('    if(rain)deferred97.push(complete97);else complete97();\n   }\n   for(const complete of deferred97)complete();',
          '''    if(rain)deferred97.push(complete97);else complete97();
    };
    if(parallel102)profiles105.push(resolve105);else resolve105();
   }
   if(parallel102)parallel102.ready();
   for(const solve of profiles105)solve();
   for(const complete of deferred97)complete();''')
    # Record actual times between successive phase boundaries in one pose.
    patch(' function sample(v,t){\n  clock=t;', ''' const phases105=window.phases105={};
 window.phase105=function(name){
  const t=performance.now();
  if(name)phases105[name]=(phases105[name]||0)+t-phase105.last;
  phase105.last=t;
 };
 function sample(v,t){
  window.phase105();
  clock=t;''')
    patch('  try{window.fitFrame(v,t)}finally{v.defer96=false}', '  try{window.fitFrame(v,t)}finally{v.defer96=false}\n  window.phase105("post");')
    patch('  if(v.draw96){v.draw96.draw();v.draw96=null}', '  window.phase105();\n  if(v.draw96){v.draw96.draw();v.draw96=null}')
    patch('  invalid=changed=false;', '  window.phase105("render");\n  invalid=changed=false;')
    patch(' state.tailor.step(elapsed);', ' window.phase105("pose");\n state.tailor.step(elapsed);')
    patch(' view.drawn105=false;', ' window.phase105("drape");\n view.drawn105=false;')
    patch('   parallel102=rain&&window.chest102?.start', '   window.phase105("sleeves");\n   parallel102=rain&&window.chest102?.start')
    patch('   if(rain)skirt?.();','   window.phase105("upload");\n   if(rain)skirt?.();\n   window.phase105("skirt");')
    patch('   const packed99=parallel102||rain&&', '   window.phase105("attachments");\n   const packed99=parallel102||rain&&')
    patch('   if(parallel102)parallel102.ready();','   window.phase105("profiles");\n   if(parallel102)parallel102.ready();\n   window.phase105("join");')
    patch('   for(const complete of deferred97)complete();','   window.phase105("rays");\n   for(const complete of deferred97)complete();\n   window.phase105("contacts");')
    (DST/'studio.js').write_bytes(text.encode())
    (DST/'stage.json').write_text('{"port":18906}')
    (DST/'verify.cjs').write_bytes((SRC/'verify.cjs').read_bytes().replace(b'18905/',b'18906/'))
    subprocess.run(['node','--check',DST/'studio.js'],check=True)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=DST
        wasm97.serve()
    else:
        build()
