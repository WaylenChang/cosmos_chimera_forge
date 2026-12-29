"""Project the current chest while waiting for the sleeve and skirt inputs."""
import perf329
import perf342
import perf355
import perf356
from perf329 import here,release

room=release.BASE/'perf358'
port=19168


def transform(source,binary,room=room):
    src=perf356.transform(source,binary,room)
    return add_chest(src)


def add_chest(src):
    start=src.index(' function thread(mount){',src.index('window.chest102='))
    end=src.index(' return {stats,',start)
    src=src[:start]+(here/'chest358.js').read_text()+src[end:]
    old="""   flag[3]=k.project102(layout.table,flag[2],layout.faces,layout.uv);
   k.refit101(layout.faces,flag[3]);
   k.raster(layout.uv,flag[3],layout.seat,360,680);"""
    ready='   if(parallel102)parallel102.ready();'
    hook='    if(overlap349)window.phase105("skirt");'
    release.require(src.count(old)==src.count(ready)==src.count(hook)==1,'Chest projection hooks')
    return (src.replace(old,'   launch358();').replace(ready,'')
            .replace(hook,hook+'\n '+ready+'\n    window.phase105("join");'))


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=perf355.panel))
