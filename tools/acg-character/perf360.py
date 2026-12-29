"""Parallelize disjoint skirt groups before the common convergence test."""
import perf329
import perf339
import perf342
import perf356
from perf329 import here,release

room=release.BASE/'perf360'
port=19170


def panel(folder,source='ring360.c',extra=''):
    return perf339.compile_cloth(folder,source,
        ',--export=rays347,--export=unfold347,--export=edges353,--export=fit353'
        ',--export=data354,--export=material354,--export=inputs355,--export=coupled355'
        ',--export=partial360,--export=finish360'+extra)


def transform(source,binary,room=room):
    src=perf356.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('flag[1]=api.coupled355(count,n,passes);',
           'flag[1]=(job.split?api.partial360:api.coupled355)(count,n,passes);')
    change('window.ringStats356={remote:0','window.ringStats356={components:0,remote:0')
    change('function ring356(api,count,n,passes,rays){',
           (here/'split360.js').read_text()+'function single360(api,count,n,passes,rays){')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=panel))
