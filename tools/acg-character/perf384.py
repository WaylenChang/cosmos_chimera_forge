"""Batch current waist frames and material-space vertex offsets."""
import perf329
import perf370
import perf372
import perf379
import perf380
from perf329 import here,release

room=release.BASE/'perf384'
port=19194


def panel(folder):
    return perf372.panel(folder,'cut384.c',',--export=frames357,--export=cut384,--export=write384')


def compile_cloth():
    path=room/'solver379.c'
    path.write_text(perf379.generate())
    return perf370.compile_cloth(room,panel,path)


def transform(source,binary):
    return add_cut(perf380.transform(source,binary,room))


def add_cut(src):
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    mark='function skirtMaterial('
    change(mark,(here/'waist357.js').read_text()+(here/'cut384.js').read_text()+mark)
    change('shared:0,loads:0,substeps:0,slips:0','shared:0,loads:0,substeps:0,slips:0,rows:0,written384:0')
    hook='   outer.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);\n   for(const {offset,m:frame,inv} of table.values()){'
    change(hook,'   if(pose){frames357(pose,m,table,skinIndex,skinWeight,outer,bone);continue}\n'+hook)
    hook='  for(const {map,p,t} of pieces){\n   if(closed){'
    change(hook,"""  for(const {map,p,t} of pieces){
   if(pose&&write384(map,nodes,columns,closed,t,p,cloth331)){
    t.dirty=true;p.needsUpdate=true;continue;
   }
   if(closed){""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
