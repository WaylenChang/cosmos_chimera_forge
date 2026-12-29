"""Transfer contiguous sleeve matrix blocks while preserving Three.js views."""
import perf329
import perf389
import perf392
from perf329 import release

room=release.BASE/'perf401'
port=19211


def transform(source,binary,room=room):
    src=perf392.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('window.sleeveStats335??={surfaces392:', 'window.sleeveStats335??={packed401:0,surfaces392:')
    change('  const outer=new M(),bone=new M(),p=vectors(),base=vectors();',"""  // Each panel owns the current results until both walls have been written.
  const storage=table.storage401=new Float64Array(25*table.size);
  let offset401=0;
  for(const row of table.values()){
   row.m.toArray(storage,offset401);
   row.inv.toArray(storage,offset401+16);
   row.m.elements=storage.subarray(offset401,offset401+16);
   row.inv.elements=storage.subarray(offset401+16,offset401+25);
   offset401+=25;
  }
  const outer=new M(),bone=new M(),p=vectors(),base=vectors();""")
    change('  for(let i=0;i<n;i++){\n   const q=rows[start+i];\n   q.m.fromArray(out,25*i);',"""  if(table.storage401){
   table.storage401.set(out.subarray(0,n*25),25*start);
   stats.packed401+=n;
  }else for(let i=0;i<n;i++){
   const q=rows[start+i];
   q.m.fromArray(out,25*i);""")
    change('flatMap(r=>r.m.elements.slice(0,12))','flatMap(r=>Array.from(r.m.elements.subarray(0,12)))')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf389.compile_cloth(room,perf392.panel))
