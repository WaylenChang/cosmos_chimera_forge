"""Keep all matrix products and the reference switch local to this pose."""
import perf329
import perf342
import perf347
import perf349
from perf329 import release

room=release.BASE/'perf350'
port=19160


def transform(source,binary,room=room):
    src=perf349.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('  thigh.update();\n  for(const [sk,table] of frames){\n   const matrices=[];',
           '''  thigh.update();
  window.phase105("thigh350");
  const reference=!!window.baseline329;
  const pose=new Map();
  for(const [sk,table] of frames){
   const matrices=sk.bones.map((b,i)=>new M().multiplyMatrices(b.matrixWorld,sk.boneInverses[i]));
   pose.set(sk,matrices);''')
    change('''    const current=window.baseline329?bone.multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]):
     (matrices[id]??=new M().multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]));''',
           '''    const current=reference?bone.multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]):matrices[id];''')
    change(' }\n function finish346(view,prepared=false){',
           '''  window.phase105("material350");
  return pose;
 }
 function finish346(view,prepared=false){''')
    change(' function snapshot349(){\n  const buffers=new Set(),matrices=new Map();',
           ' function snapshot349(matrices){\n  const buffers=new Set();')
    change('  finish.prepare(view);\n  const snapshot=snapshot349();',
           '''  window.phase105("waist350");
  const matrices=finish.prepare(view);
  const snapshot=snapshot349(matrices);''')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=perf347.panel))
