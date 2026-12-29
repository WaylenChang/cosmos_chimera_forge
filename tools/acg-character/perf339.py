"""Parallel independent inner/outer panel fitting after ring preconditioning."""
import perf329
import perf338
from perf329 import release,here

room=release.BASE/'perf339'
port=19149


def compile_cloth(room=room,source='finish339.c',extra=''):
    return perf329.compile_strip(room,source,
        ',--export=layout,--export=foldCapacity,--export=fold'
        ',--export=panelLimit,--export=faceLimit,--export=panelBuffer,--export=panel'
        ',--export=pointLimit,--export=pieceLimit,--export=vertexBuffer,--export=pieceBuffer,--export=rings'
        ',--export=sleeve,--export=circle,--export=shell,--export=finish339,--export=extra339'+extra)


def transform(source,binary):
    src=perf338.transform(source,binary)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('function waistPanels(){',(here/'lanes339.js').read_text()+'\nfunction waistPanels(){')
    change(' function inner292(s,passes){',(here/'batch339.js').read_text()+'\n function inner292(s,passes){')
    change('   for(const s of active)balance313(s);',
           '   const fitted339=batch339(active);\n   if(!fitted339)for(const s of active)balance313(s);')
    change('   for(const surface of active){\n   const {n,width,world,gap,lining,guide,innerCut}=surface;',
           '   for(const surface of active){\n   if(!fitted339){\n   const {n,width,world,gap,lining,guide,innerCut}=surface;')
    change('    limit313(surface,true);\n    if(trace)', '    limit313(surface,true);\n   }\n    if(trace)')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
