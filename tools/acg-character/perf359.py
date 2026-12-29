"""Fuse current sleeve normals, lining projection and upper arm response."""
import perf329
import perf342
import perf355
import perf356
from perf329 import release,here

room=release.BASE/'perf359'
port=19169


def transform(source,binary,room=room):
    src=perf356.transform(source,binary,room)
    i=src.index(' function support172(){',src.index('function worker335('))
    j=src.index(' const planes162=',i)
    old=src[i:j]
    bins=old[old.index('  const {origin,axis,inv}'):old.index('  for(let c=0;c<W;c++){')]
    new=""" function support172(){
  if(ids172.length>32768)return original359();
"""+bins+(here/'support359.js').read_text()+' }\n'
    return src[:i]+new+old.replace('function support172()', 'function original359()')+src[j:]


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,here/'support359.c',perf355.panel))
