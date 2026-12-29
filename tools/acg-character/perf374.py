"""Parallel current-panel lining recovery with sequential thigh vetoes."""
import perf329
import perf370
import perf372
from perf329 import release,here

room=release.BASE/'perf374'
port=19184


def transform(source,binary,room=room):
    src=perf372.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    # Use the same directions and operation order as the main instance.
    a=src.index(' const rays347=')
    b=src.index(' const stats372=',a)
    rays=src[a:b].replace('cloth331.','api.')
    change('function finishLane339(api){','function finishLane339(api){\n'+rays)
    change('32+8*(17*n+5*faces.length)','32+8*(26*n+5*faces.length+2)')
    change('32+8*(17*n+5*faces)','32+8*(26*n+5*faces+2)')
    change('  flag[1]=n;flag[2]=width;', '  values[17*n+5*faces.length]=+!!s.next;\n  flag[1]=n;flag[2]=width;')
    change('   const timing=new Float64Array(storage,16,2);',"""   const tail=17*n+5*faces;
   inner.set(values.subarray(6*n,9*n));cut.set(values.subarray(9*n,12*n));
   gap.set(values.subarray(12*n,13*n));
   const corrected=api.recover372(n,w,faces);
   if(corrected)values.set(lining.subarray(0,3*n),tail+2);
   const opened=values[tail]&&api.unfold347(n,w,faces);
   if(opened){
    values.set(world.subarray(0,3*n),tail+2+3*n);
    values.set(lining.subarray(0,3*n),tail+2+6*n);
   }
   values[tail+1]=corrected+2*opened;
   const timing=new Float64Array(storage,16,2);""")
    change(' const stats372=',(here/'commit374.js').read_text()+' const stats372=')
    change('  let active=panels;\n  for(const strength', '  let active=panels,clear374=false;\n  for(const strength')
    change('   phase368("contact");','   clear374=strength===1&&fitted339&&!contacts.size;\n   phase368("contact");')
    change('   unfold320(surface,recover372(surface));',"""   if(clear374)commit374(surface);
   else unfold320(surface,recover372(surface));""")
    change("window.recovery372??={clear:0","window.recovery372??={parallel:0,clear:0")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf370.compile_cloth(room,perf372.panel))
