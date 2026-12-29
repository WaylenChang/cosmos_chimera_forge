"""Project complete strips and apply the ring correction in one current buffer."""
import perf329
import perf339
import perf342
import perf354
from perf329 import release

room=release.BASE/'perf355'
port=19165


def panel(folder):
    return perf339.compile_cloth(folder,'ring355.c',
        ',--export=rays347,--export=unfold347,--export=edges353,--export=fit353'
        ',--export=data354,--export=material354,--export=inputs355,--export=coupled355')


def transform(source,binary,room=room):
    src=perf354.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change(' function rings332(panels){',''' const raw355=new Float64Array(cloth331.memory.buffer,cloth331.inputs355(0),pointLimit332*4);
 const routes355=new Float64Array(cloth331.memory.buffer,cloth331.inputs355(1),pieceLimit332*12);
 const stats355=window.coupledStats355??={jobs:0,rows:0};
 function rings332(panels){
  const passes=arguments[1];''')
    change('   fabric332[k*5+3]=s.fabric.give;', '''   if(passes){
    const o=k*12,r=s.route319;
    if(r){
     r.axis.toArray(routes355,o);r.normal.toArray(routes355,o+3);
     r.a.toArray(routes355,o+6);routes355[o+9]=r.gain;
    }
    routes355[o+10]=s.tension301??1;routes355[o+11]=+!!r;
    for(let i=0;i<s.n;i++){
     const j=(start+i)*4;
     s.start301[i].toArray(raw355,j);raw355[j+3]=s.join[i];
    }
   }
   fabric332[k*5+3]=s.fabric.give;''')
    change('  cloth331.rings(count,start);','''  if(passes){
   const rows=cloth331.coupled355(count,start,passes);
   stats329.jobs+=rows;stats355.rows+=rows;stats355.jobs++;
  }else cloth331.rings(count,start);''')
    change('  precondition291(panels,passes);','''  if(!window.baseline329&&panels.every(s=>s.start301)&&rings332(panels,passes))return;
  precondition291(panels,passes);''')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=panel))
