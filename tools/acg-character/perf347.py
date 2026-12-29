"""Accelerate the final two-wall inversion search after current thigh contact."""
import perf329
import perf339
import perf342
import perf346
from perf329 import release,here

room=release.BASE/'perf347'
port=19157


def panel(folder):
    return perf339.compile_cloth(folder,'unfold347.c',',--export=rays347,--export=unfold347')


def transform(source,binary,room=room):
    src=perf346.transform(source,binary,room)
    marker=' function unfold320(s){'
    release.require(src.count(marker)==1,'Unfold layout')
    return src.replace(marker,(here/'unfold347.js').read_text()+' function original347(s){')


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=panel))
