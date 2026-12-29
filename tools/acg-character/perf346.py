"""Prepare the current thigh tree and material frames before the sleeve barrier."""
import perf329
import perf342
from perf329 import release

room=release.BASE/'perf346'
port=19156


def transform(source,binary,room=room):
    src=perf342.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change(' return view=>{\n  thigh??=thigh301(view);',''' function prepare346(view){
  // The current body has joined. Neither the sleeve jobs nor the pressure
  // correction changes bone transforms or the thigh surface.
  thigh??=thigh301(view);''')
    change('  for(const [sk,table] of frames)for(const {m,k,ids,w,f,inverse} of table.values()){',
           '''  for(const [sk,table] of frames){
   const matrices=[];
   for(const {m,k,ids,w,f,inverse} of table.values()){''')
    change('    bone.multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]);\n    for(let a=0;a<16;a++)f.elements[a]+=weight*bone.elements[a];',
           '''    const current=window.baseline329?bone.multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]):
     (matrices[id]??=new M().multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]));
    for(let a=0;a<16;a++)f.elements[a]+=weight*current.elements[a];''')
    change('  for(const surface of surfaces){if(surface.tube){round164(surface);continue}',
           '''  }
 }
 function finish346(view,prepared=false){
  if(!prepared)prepare346(view);
  for(const surface of surfaces){if(surface.tube){round164(surface);continue}''')
    change('''  finishTrim();view.cloth86.finishHardware=finishHardware;
 };
}''','''  finishTrim();view.cloth86.finishHardware=finishHardware;
 }
 finish346.prepare=prepare346;
 return finish346;
}''')
    release.require(src.index('return finish346;')<src.index('function stitchTrim('),'Lost skirt finish')
    change(' function pressure337(finish){',' function pressure337(finish,prepared=false){')
    change('  skirts();finish?.(view);','  skirts();finish?.(view,prepared);')
    change('  const finish=integrate337();\n  return ()=>pressure337(finish);',
           '''  const finish=integrate337();
  if(!finish||window.baseline329)return ()=>pressure337(finish);
  finish.prepare(view);
  return ()=>pressure337(finish,true);''')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room))
