"""Reuse immutable lining edge lengths for the current panel solve."""
import perf329
import perf370
import perf372
import perf379
import perf387
from perf329 import release

room=release.BASE/'perf393'
port=19203


def compile_cloth():
    path=room/'solver379.c'
    path.write_text(perf379.generate())
    def panel(folder):
        return perf372.panel(folder,'edges393.c',',--export=sweep373,--export=resume387')
    return perf370.compile_cloth(room,panel,path)


def transform(source,binary):
    return perf387.transform(source,binary,room)


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
