"""Use a flat, stackless BVH for the two fine sleeve solvers."""
import perf329
import perf342
from perf329 import here,release

room=release.BASE/'perf345'
port=19155


def transform(source,binary):
    src=perf342.transform(source,binary,room)
    start=src.index('function armContact196(',src.index('function worker335('))
    i=src.index(' function tree(a){',start)
    j=src.index(' function pierce(',i)
    k=src.index(' function visit(node){',j)
    end=src.index(' function check(p,activeOnly=false)',k)
    release.require('let a,b,c,best;' in src[j:k],'Arm contact layout')
    return src[:i]+src[j:k]+(here/'tree345.js').read_text()+src[end:]


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room))
