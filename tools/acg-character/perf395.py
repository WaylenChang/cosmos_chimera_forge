"""Preserve yarn summation order while sharing passes on the current fields."""
import perf329
import perf379
import perf389
from perf329 import release,here

room=release.BASE/'perf395'
port=19205


def generate():
    src=perf379.generate()
    start=src.index('  for(int sweep=0;sweep<3;sweep++){',src.index('static void solve182('))
    end=src.index('  for(int i=W;i<N-W;i++){',start)
    release.require(src[start:end].count('project182(')==3,'Unexpected membrane sweep')
    return src[:start]+(here/'sweep395.c').read_text()+src[end:]


def transform(source,binary):
    return perf389.transform(source,binary,room)


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf389.compile_cloth(room,generate=generate))
