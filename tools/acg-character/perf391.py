"""Batch sleeve frame products and reuse exact current outer positions."""
import perf329
import perf389
from perf329 import release

room=release.BASE/'perf391'
port=19201


def transform(source,binary,room=room):
    src=perf389.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('function frames357(pose,m,table,ids,weights,outer,bone){',
           'function frames357(pose,m,table,ids,weights,outer,bone,stats=window.waistStats351){')
    change('window.waistStats351.rows+=n;', 'stats.rows+=n;')
    change('window.sleeveStats335??={remote369:', 'window.sleeveStats335??={rows:0,writes391:0,remote369:')
    mark='function sleevePanels(silk,view){'
    a=src.index(mark)
    b=src.index('function motion88()',a)
    part=src[a:b]
    start=part.index('   let products;')
    end=part.index('   for(let i=0;i<N;i++){',start)
    matrix=part[start:end]
    part=part[:start]+"""   if(pose){
    const stats=window.sleeveStats335;
    frames357(pose,mesh,table,skinIndex,skinWeight,outer,bone,stats);
    stats.panels375++;
   }else{
"""+matrix[matrix.index('   outer.multiplyMatrices'):].replace(
        'products?(products[id]??=new M().multiplyMatrices(mesh.skeleton.bones[id].matrixWorld,mesh.skeleton.boneInverses[id])):', '')+'   }\n'+part[end:]
    part=part.replace('table.set(key,{ids,weights,','table.set(key,{offset:4*i,ids,weights,')
    release.require('offset:4*i' in part and 'products?' not in part,'Unexpected sleeve blend')
    src=src[:a]+part+src[b:]
    change('  for(const [f,{position,refs,base}] of panels.entries()){',"""  for(const [f,{position,refs,base}] of panels.entries()){
   if(pose375){
    write391(panels[f],draw154[f],dirs172[f],thickness172[f],u,air,wind);
    stats335.writes391+=2*N;
    continue;
   }""")
    change(mark,"""// The solver and upper seam only edit draw154 and base. p is the outer
// world position at this step's read. Compute the inner transform separately.
function write391({position,refs,p},draw,dirs,thickness,u,air,wind){
 const n=draw.length;
 for(let i=0;i<n;i++){
  const lining=i+n,d=draw[i];
  u.copy(dirs[i]).setLength(thickness[i]).add(d);
  const world=air.fromBufferAttribute(position,lining).applyMatrix4(refs[lining].m);
  wind.subVectors(d,p[i]).applyMatrix3(refs[i].inv);
  position.setXYZ(i,position.getX(i)+wind.x,position.getY(i)+wind.y,position.getZ(i)+wind.z);
  wind.subVectors(u,world).applyMatrix3(refs[lining].inv);
  position.setXYZ(lining,position.getX(lining)+wind.x,position.getY(lining)+wind.y,position.getZ(lining)+wind.z);
 }
}
"""+mark)
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf389.compile_cloth(room))
