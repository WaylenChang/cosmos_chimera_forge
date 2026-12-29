"""Reuse bone products within a single current sleeve or strap evaluation."""
import perf329
import perf370
import perf372
from perf329 import release,here

room=release.BASE/'perf375'
port=19185


def transform(source,binary,room=room):
    return add_products(perf372.transform(source,binary,room))


def add_products(src):
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('  for(let k=0;k<ids.length;k++){\n   const id=ids[k];\n   body172.boneTransform(id,v.fromBufferAttribute(attr172.position,id)).applyMatrix4(body172.matrixWorld).toArray(data.points,k*3);',
           """  const sk=body172.skeleton;
  // The bundled boneTransform reloads the current geometry into the output.
  // Only a custom method may consume the supplied fitting source position.
  const read375=body172.boneTransform===THREE.SkinnedMesh.prototype.boneTransform?
   skin341(body172,sk.bones.map((b,i)=>new THREE.Matrix4().multiplyMatrices(b.matrixWorld,sk.boneInverses[i]))):
   (id,out)=>body172.boneTransform(id,out.fromBufferAttribute(attr172.position,id));
  stats335.armPoints375+=ids.length;
  for(let k=0;k<ids.length;k++){
   const id=ids[k];
   read375(id,v).applyMatrix4(body172.matrixWorld).toArray(data.points,k*3);""")
    change('window.sleeveStats335??={checks365:0','window.sleeveStats335??={armPoints375:0,panels375:0,checks365:0')
    change('  for(const p of panels)p.read();','  const pose375=window.baseline329?null:new Map();\n  for(const p of panels)p.read(pose375);')
    change('  function read(){\n   outer.multiplyMatrices(mesh.matrixWorld,mesh.bindMatrixInverse);',"""  function read(pose){
   let products;
   if(pose){
    products=pose.get(mesh.skeleton);
    if(!products){products=[];pose.set(mesh.skeleton,products)}
    window.sleeveStats335.panels375++;
   }
   outer.multiplyMatrices(mesh.matrixWorld,mesh.bindMatrixInverse);""")
    change('     bone.multiplyMatrices(mesh.skeleton.bones[id].matrixWorld,mesh.skeleton.boneInverses[id]);\n     for(let k=0;k<16;k++)m.elements[k]+=weights[j]*bone.elements[k];',"""     const current=products?(products[id]??=new M().multiplyMatrices(mesh.skeleton.bones[id].matrixWorld,mesh.skeleton.boneInverses[id])):
      bone.multiplyMatrices(mesh.skeleton.bones[id].matrixWorld,mesh.skeleton.boneInverses[id]);
     for(let k=0;k<16;k++)m.elements[k]+=weights[j]*current.elements[k];""")
    # Keep the original branch for other roles and the paired control.
    change('  let projected95;\n  function write(m,p,i,v){',"""  let projected95;
  const groups375=new WeakMap();
  const bandStats375=window.bandStats375??={vertices:0,inverses:0};
  function write(m,p,i,v){
   if(!rain||window.baseline329)return original375(m,p,i,v);
   let piece=groups375.get(m);
   if(!piece||piece.g!==m.geometry){piece={g:m.geometry};groups375.set(m,piece)}
   const group=groups94(piece)[i];
   bandStats375.vertices++;
   if(group.pose375!==projected95){
    group.valid375=prepare375(m,i,group.inverse);
    group.pose375=projected95;
    bandStats375.inverses++;
   }
   if(group.valid375){v.applyMatrix4(group.inverse);p.setXYZ(i,v.x,v.y,v.z)}
  }
  function original375(m,p,i,v){
   if(prepare375(m,i,skin)){v.applyMatrix4(skin);p.setXYZ(i,v.x,v.y,v.z)}
  }
  function prepare375(m,i,target){""")
    change('   if(Math.abs(skin.determinant())<1e-7)return;\n   v.applyMatrix4(skin.invert());p.setXYZ(i,v.x,v.y,v.z);',
           '   if(Math.abs(skin.determinant())<1e-7)return false;\n   target.copy(skin.invert());return true;')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf370.compile_cloth(room,perf372.panel))
