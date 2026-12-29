"""Batch waist transforms in the original multiplication order."""
import perf329
import perf339
import perf342
import perf351
import perf356
from perf329 import release, here

room=release.BASE/'perf357'
port=19167


def panel(folder):
    return perf339.compile_cloth(folder,'waist357.c',
        ',--export=rays347,--export=unfold347,--export=edges353,--export=fit353'
        ',--export=data354,--export=material354,--export=inputs355,--export=coupled355'
        ',--export=waist351,--export=project351,--export=frames357')


def transform(source,binary,room=room):
    src=perf351.add_waist(perf356.transform(source,binary,room))
    marker='function waist351(nodes,links,columns){'
    hook='   outer.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);\n   for(const {offset,m:frame,inv} of table.values()){'
    release.require(src.count(marker)==src.count(hook)==1,'Waist frame hooks')
    src=src.replace(marker,(here/'waist357.js').read_text()+marker)
    return src.replace(hook,'   if(pose){frames357(pose,m,table,skinIndex,skinWeight,outer,bone);continue}\n'+hook)


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=panel))
