"""Batch the current skinned material frames after waist integration."""
import perf329
import perf339
import perf342
import perf353
from perf329 import here,release

room=release.BASE/'perf354'
port=19164


def panel(folder):
    return perf339.compile_cloth(folder,'material354.c',
        ',--export=rays347,--export=unfold347,--export=edges353,--export=fit353'
        ',--export=data354,--export=material354')


def transform(source,binary,room=room):
    src=perf353.transform(source,binary,room)
    marker=' function prepare346(view){'
    hook='   pose.set(sk,matrices);'
    release.require(src.count(marker)==src.count(hook)==1,'Frame batch marker')
    src=src.replace(marker,(here/'material354.js').read_text()+marker)
    return src.replace(hook,hook+'\n   if(!reference){run354(matrices,table);continue}')


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=panel))
