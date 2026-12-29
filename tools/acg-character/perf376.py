"""Run each sleeve yarn recurrence across its two walls using binary64 SIMD."""
import perf329
import perf342
import perf370
import perf372
from perf329 import release,here

room=release.BASE/'perf376'
port=19186


def transform(source,binary):
    return perf372.transform(source,binary,room)


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf370.compile_cloth(room,perf372.panel,here/'weave376.c'))
    import sys
    if '--serve' not in sys.argv:
        for mode,flags in [('vector',[]),('strict',['-fno-slp-vectorize','-fno-vectorize'])]:
            perf342.compile_weave(room/(mode+'.wasm'),here/'weave376.c',['-msimd128',*flags],' scalar376')
