"""Batch current body, arm and skirt skinning in double precision."""
import base64
import subprocess
import perf329
import perf389
import perf392
from perf329 import here,release

room=release.BASE/'perf396'
port=19206


def compile_cloth(room=room,source=here/'skin396.c',extra=''):
    compile_skin(room,source,extra)
    return perf389.compile_cloth(room,perf392.panel)


def compile_skin(room,source=here/"skin396.c",extra=""):
    subprocess.run([release.BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
        '-I',here,'-nostdlib','-O3','-ffp-contract=off','-fno-builtin',
        '-Wl,--no-entry,--export=stream396,--export=skin396'+extra,
        '-o',room/'skin396.wasm',source],check=True)


def transform(source,binary,room=room):
    src=perf392.transform(source,binary,room)
    return add_skin(src,room)


def add_skin(src,room):
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    kernel=base64.b64encode((room/'skin396.wasm').read_bytes()).decode()
    entry='function skin341(mesh,bones){'
    change(entry,(here/'skin396.js').read_text()+
        "const current396=skinBatch396(new WebAssembly.Instance(new WebAssembly.Module(Uint8Array.from(atob('"+
        kernel+"'),c=>c.charCodeAt(0)))).exports);\n"+entry)
    a=src.index('  const read375=body172.boneTransform')
    b=src.index('  for(let f=0;f<2;f++)for(let i=0;i<N;i++){',a)
    part=src[a:b]
    release.require('data.points,k*3' in part and 'stats335.armPoints375' in part,'Arm upload')
    src=src[:a]+"""  const bones396=sk.bones.map((b,i)=>new THREE.Matrix4().multiplyMatrices(b.matrixWorld,sk.boneInverses[i]));
  stats335.armPoints375+=ids.length;
  if(!current396(body172,bones396,ids,data.points,'arm')){
   const read=body172.boneTransform===THREE.SkinnedMesh.prototype.boneTransform?
    skin341(body172,bones396):(id,out)=>body172.boneTransform(id,out.fromBufferAttribute(attr172.position,id));
   for(let k=0;k<ids.length;k++)read(ids[k],v).applyMatrix4(body172.matrixWorld).toArray(data.points,k*3);
  }
"""+src[b:]
    change(' const points368=Array.from(points),order368=[];',""" const points368=Array.from(points),order368=[];
 const samples396=Uint32Array.from(points.keys());""")
    change('  for(let j=0;j<points368.length;j++){\n   const [i,v]=points368[j];',
           """  if(current396(body,matrices,samples396,positions,'leg')){
   // Preserve the JS geometry used by the full fallback tree.
   for(let j=0;j<points368.length;j++)points368[j][1].fromArray(positions,3*j);
  }else for(let j=0;j<points368.length;j++){
   const [i,v]=points368[j];""")
    change('   for(let i=0;i<p.count;i++)read(i,v).applyMatrix4(m.matrixWorld).toArray(t.world349,3*i);',
           """   if(!current396(m,bones,null,t.world349,'skirt'))
    for(let i=0;i<p.count;i++)read(i,v).applyMatrix4(m.matrixWorld).toArray(t.world349,3*i);""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
