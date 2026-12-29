"""Allow five current panel lanes after both sleeve joins."""
import perf329
import perf389
import perf392
from perf329 import release

room=release.BASE/'perf406'
port=19216


def transform(source,binary):
    src=perf392.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('Math.min(3,Math.max(0,(navigator.hardwareConcurrency||2)-2))',
           'Math.min(5,Math.max(0,(navigator.hardwareConcurrency||2)-2))')
    change('window.finishStats339={batches:0','window.finishStats339={fourth406:0,fifth406:0,batches:0')
    change('   if(timing[0])stats339.remote++;else stats339.main++;',"""   if(timing[0])stats339.remote++;else stats339.main++;
   if(timing[0]===4)stats339.fourth406++;
   if(timing[0]===5)stats339.fifth406++;""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf389.compile_cloth(room,perf392.panel))
