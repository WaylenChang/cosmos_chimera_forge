"""Share current bind-space results between the hip field and leg collision surface."""
import perf329
import perf396
from perf329 import here,release

room=release.BASE/'perf397'
port=19207


def compile_cloth():
    # Reuse the exact field104 splat with the same browser math imports.
    source=(here/'chest104.c').read_text()
    start=source.index('  double u=arm?')
    stop=source.rindex('\n }')
    body=source[start:stop].replace('r<.04))continue;', 'r<.04))return;')
    path=room/'hip397.c'
    path.write_text("""#define HIP397
#include "skin396.c"
__attribute__((import_module("env"),import_name("angle"))) double angle(double,double);
__attribute__((import_module("env"),import_name("hypot2"))) double hypot2(double,double);
static void splat397(Point396 p){
 const int arm=0,side=0,lining=0,W=80,H=52;
 float *field=field397;
"""+body+'\n}\n')
    return perf396.compile_cloth(room,path,',--export=shared397')


def transform(source,binary):
    src=perf396.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('c=>c.charCodeAt(0)))).exports);\nfunction skin341', 'c=>c.charCodeAt(0))),{env:{angle:Math.atan2,hypot2:Math.hypot}}).exports);\nfunction skin341')
    change(' let body,pose;\n return function batch(m,bones,ids,dst,role){',""" let body,pose,serial=0,prepared;
 const field=new Float32Array(mem,api.stream396(6),4160);
 const map=new Float64Array(mem,api.stream396(7),16);
 stats.hip=stats.shared=0;
 return function batch(m,bones,ids,dst,role,token,transform){""")
    change('  if(dst.length!==3*count)',"""  const hip=role==='hip';
  const fresh=role==='leg'&&token&&prepared?.token===token&&m===prepared.m&&
   prepared.p===p&&prepared.array===p.array&&prepared.pv===p.version&&
   prepared.w===w&&prepared.s===s&&prepared.wa===w.array&&prepared.sa===s.array&&
   prepared.wv===w.version&&prepared.sv===s.version;
  const epoch=hip?++serial:fresh?prepared.epoch:0;
  if(epoch>0xffffffff)throw Error('Hip sample epoch exhausted');
  prepared=null;
  if(dst.length!==(hip?4160:3*count))""")
    change('  api.skin396(n,count,bones.length,+!!ids,offset);\n  dst.set(result.subarray(0,3*count));',"""  if(hip){transform.toArray(map);field.set(dst)}
  api.skin396(n,count,bones.length,+!!ids,offset,epoch,+hip);
  if(hip){
   prepared={token,epoch,m,p,array:p.array,pv:p.version,w,s,wa:w.array,sa:s.array,wv:w.version,sv:s.version};
   dst.set(field);
  }else{
   stats.shared+=api.shared397();dst.set(result.subarray(0,3*count));
  }""")
    change('  if(pose!==bones){','  if(hip||pose!==bones){')
    change(' function integrate337(){',' function integrate337(token397){')
    change('  legs73.advance318();','  legs73.advance318(token397);')
    change('  const finish=integrate337();','  const token397={},finish=integrate337(token397);')
    change('const matrices=finish.prepare(view);','const matrices=finish.prepare(view,token397);')
    change('function prepare346(view){','function prepare346(view,token397){')
    change('  thigh.update();','  thigh.update(token397);')
    change(' function update368(){',' function update368(token397){')
    change("current396(body,matrices,samples396,positions,'leg')","current396(body,matrices,samples396,positions,'leg',token397)")
    change(' function advance318(){\n  prior.set(field);oldHip.copy(inv);\n  update();',' function advance318(token397){\n  prior.set(field);oldHip.copy(inv);\n  update(token397);')
    change(' function update(){\n  inv.multiplyMatrices(skin.bones[index]', ' function update(token397){\n  inv.multiplyMatrices(skin.bones[index]')
    mark='  if(window.chest102?.field(field,body,map,bones,ids,arm,side,false))return;'
    change(mark,"""  if(token397&&!arm&&window.chest102&&current396(body,bones,ids,field,'hip',token397,map)){
   window.chest102.stats.fields++;return;
  }
"""+mark)
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
