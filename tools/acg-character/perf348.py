"""Rebuild 347 with the verified skirt closure and a distinct evidence directory."""
import perf329
import perf342
import perf347
from perf329 import release

room=release.BASE/'perf348'
port=19158


def transform(source,binary):
    return perf347.transform(source,binary,room)


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=perf347.panel))
