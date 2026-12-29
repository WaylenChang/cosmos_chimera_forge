"""Reuse the current pressure pass's exact per-skeleton bone matrices."""
import perf329
import perf339
import perf340
from perf329 import release,here

room=release.BASE/'perf341'
port=19151


def transform(source,binary):
    src=perf340.transform(source,binary)
    start=src.index('function skirt56(')
    target="""   for(let i=0;i<p.count;i++){
    m.boneTransform(i,v.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).sub(center);"""
    release.require(src[start:].count(target)==1,'Skirt pressure loop')
    return src[:start]+(here/'skin341.js').read_text()+'\n'+src[start:].replace(target,
        """   const read341=skin341(m,bones);
   for(let i=0;i<p.count;i++){
    read341(i,v).applyMatrix4(m.matrixWorld).sub(center);""")


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf339.compile_cloth(room))
