"""Batch both sleeve faces using the exact outer-first skinning product."""
import perf329
import perf360
import perf362
import perf363
from perf329 import release,here

room=release.BASE/'perf364'
port=19174


def panel(folder):
    return perf360.panel(folder,extra=',--export=frames357')


def transform(source,binary,room=room):
    src=perf363.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    marker='function sleevePanels(silk,view){'
    frames=(here/'waist357.js').read_text().replace('outer,bone){','outer,bone,stats=window.waistStats351){')
    change(marker,frames.replace('window.waistStats351.rows+=n','stats.rows+=n')+marker)
    change('if(!table.has(key))table.set(key,{ids,weights,m:new M(),inv:new THREE.Matrix3()});',
           'if(!table.has(key))table.set(key,{offset:i*4,ids,weights,m:new M(),inv:new THREE.Matrix3()});')
    change('  for(const p of panels)p.read();',"""  const armPose364=window.baseline329?null:{};
  for(const p of panels)p.read(armPose364);""")
    change("""  function read(){
   outer.multiplyMatrices(mesh.matrixWorld,mesh.bindMatrixInverse);
   for(const {ids,weights,m,inv} of table.values()){""","""  function read(armPose364){
   if(armPose364){
    frames357(armPose364,mesh,table,skinIndex,skinWeight,outer,bone,window.sleeveStats335);
    window.sleeveStats335.panels364++;
   }else{
   outer.multiplyMatrices(mesh.matrixWorld,mesh.bindMatrixInverse);
   for(const {ids,weights,m,inv} of table.values()){""")
    change('   for(let i=0;i<N;i++){\n    p[i].fromBufferAttribute(position,i).applyMatrix4(refs[i].m);',
           '   }\n   for(let i=0;i<N;i++){\n    p[i].fromBufferAttribute(position,i).applyMatrix4(refs[i].m);')
    change('window.sleeveStats335??={launched:0','window.sleeveStats335??={panels364:0,rows:0,launched:0')
    first=src.index('    const original=silk[f].source.attributes.position;',src.index('  function commit(){',src.index('function sleeveMaterial(')))
    last=src.index('    for(const j of [i,lining]){',first)
    change(src[first:last],"""    // The solved direction owns the lining. Its gauge was computed
    // once from the same immutable source and loft at mount.
    u.copy(dirs172[f][i]).setLength(thickness172[f][i]).add(d);
""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf362.compile_cloth(room,panel))
