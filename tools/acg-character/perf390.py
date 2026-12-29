"""Invalidate unchanged wall searches only within the current shell call."""
import perf329
import perf372
import perf389
from perf329 import release

room=release.BASE/'perf390'
port=19200


def panel(folder):
    return perf372.panel(folder,'local390.c',',--export=frames357,--export=cut384,--export=write384,--export=skipped390')


def transform(source,binary):
    return perf389.transform(source,binary,room)


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf389.compile_cloth(room,panel))
