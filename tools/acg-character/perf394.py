"""Stage independent ornaments during the current sleeve and chest solves."""
import perf329
import perf358
import perf371
import perf381
import perf389
from perf329 import here,release

room=release.BASE/'perf394'
port=19204


def transform(source,binary):
    src=perf389.transform(source,binary,room)
    src=perf381.add_streams(perf358.add_chest(perf371.add_early(src)))
    return stage(src)


def stage(src):
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('function normals94(g){',(here/'stage394.js').read_text()+'function normals94(g){')
    change("piece.g!==piece.source&&piece.m.userData.wardrobeSlot!=='bottoms';",
           """piece.g!==piece.source&&piece.m.userData.wardrobeSlot!=='bottoms'&&
    piece.g.computeVertexNormals===THREE.BufferGeometry.prototype.computeVertexNormals&&
    piece.p===piece.g.attributes.position&&piece.g.index&&piece.p.itemSize===3&&
    piece.g.attributes.normal.itemSize===3&&piece.p.count===piece.g.attributes.normal.count&&
    piece.p.array instanceof Float32Array&&piece.g.attributes.normal.array instanceof Float32Array;""")
    change('    apply371(r);stats371.early+=','    stage394(r,apply371);stats371.early+=')
    change("""    for(const r of late371())if(r.visible){
     apply371(r);stats371.late+=r.piece.p.count;
    }""","""    late371();
    for(const r of window.batch98.layout.parts)if(r.visible){
     if(r.pending394)publish394(r);
     else{apply371(r);stats371.late+=r.piece.p.count}
    }""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf389.compile_cloth(room))
