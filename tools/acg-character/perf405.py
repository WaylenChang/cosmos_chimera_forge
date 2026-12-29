"""Use current sleeve wait for staged ornaments after batching skin work."""
import perf329
import perf371
import perf394
import perf396
import perf398
from perf329 import release

room=release.BASE/'perf405'
port=19215


def compile_cloth():
    perf396.compile_skin(room)
    return perf398.compile_cloth(room)


def transform(source,binary):
    src=perf398.transform(source,binary,room)
    return perf394.stage(perf371.add_early(perf396.add_skin(src,room)))


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
