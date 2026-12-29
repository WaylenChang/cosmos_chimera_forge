"""Finalize strip corrections during back substitution and share rest lengths."""
import perf329
import perf370
import perf372
import perf379
import perf380
from perf329 import release

room=release.BASE/'perf386'
port=19196


def compile_cloth():
    path=room/'solver379.c'
    path.write_text(perf379.generate())
    return perf370.compile_cloth(room,lambda folder:perf372.panel(folder,'ring386.c'),path)


def transform(source,binary):
    return perf380.transform(source,binary,room)


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
