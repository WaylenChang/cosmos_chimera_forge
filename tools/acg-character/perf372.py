"""Preserve ordered lining corrections and the current contact veto."""
import perf329
import perf360
import perf370
from perf329 import release,here

room=release.BASE/'perf372'
port=19182


def panel(folder,source='recover372.c',extra=''):
    return perf360.panel(folder,source,',--export=buf365,--export=refit365,--export=check365,--export=recover372'+extra)


def transform(source,binary,room=room):
    src=perf370.transform(source,binary,room)
    mark=' function unfold320(s){'
    start=src.index(mark)
    stop=src.index(' function tangent318(',start)
    part=src[start:stop]
    release.require(part.count('if(thigh.intersects(s))return;')==1,'Unfold probe')
    part=part.replace(mark,' function unfold320(s,clear=false){').replace('if(thigh.intersects(s))return;', 'if(!clear&&thigh.intersects(s))return;')
    src=src[:start]+(here/'recover372.js').read_text()+part+src[stop:]
    pair='thigh.recover(surface);unfold320(surface);'
    release.require(src.count(pair)==1,'Recovery sequence')
    return src.replace(pair,'unfold320(surface,recover372(surface));')


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf370.compile_cloth(room,panel))
