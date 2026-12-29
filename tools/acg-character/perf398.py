"""Schedule independent sleeve folds and wall interiors before shared seams."""
import perf329
import perf389
import perf392
from perf329 import here,release

room=release.BASE/'perf398'
port=19208


def compile_cloth(room=room):
    return perf389.compile_cloth(room,lambda path:perf392.panel(path,'walls398.c'))


def transform(source,binary,room=room):
    src=perf392.transform(source,binary,room)
    a,b=src.index('function worker335('),src.index('const pool338=')
    head,worker,tail=src[:a],src[a:b],src[b:]
    def change(x,y):
        nonlocal worker
        release.require(worker.count(x)==1,x)
        worker=worker.replace(x,y)
    head=head.replace('3*bodyCount+29','3*bodyCount+33').replace('pose:take(29)','pose:take(33)')
    head=head.replace('  let k,flag,values,buf;', '  let k,flag,values,buf,engine398,fold398,wall398;')
    mark='    buf.set(data.pattern);k.pattern342(1);k.pattern177(1);'
    release.require(head.count(mark)==1,'Helper initialization')
    head=head.replace(mark,mark+"""
    // The normal panel worker already owns this module. Standalone tests
    // and a cold lane may receive the port before their other initialization.
    engine398=api||new WebAssembly.Instance(data.engine).exports;
    const memory=engine398.memory.buffer,n=2337;
    fold398=[0,1,2,3,4].map(i=>new Float64Array(memory,engine398.layout(i),i===4?20:i===3?n:3*n));
    fold398[1].set(data.pattern.subarray(0,n*3));
    fold398[3].set(data.gauge);
    fold398[4].set(data.angles);
    wall398=new Float64Array(memory,engine398.sleeve(1),10*n);
    new Float64Array(memory,engine398.circle(),24).set(data.circle);""")
    start=head.index('    buf.set(data.refresh?')
    end=head.index('    Atomics.store(flag,0,-ticket);',start)
    head=head[:start]+(here/'receive398.js').read_text()+head[end:]
    change('values:values369,pattern:face369.slice()',"""values:values369,pattern:face369.slice(),
   engine:config.module330,gauge:thickness172[1],
   angles:[-.24,.24,-.08,.08,-.025,.025,-.008,.008,-.48,.48].flatMap(a=>[Math.sin(a/2),Math.cos(a/2)]),
   circle:Array.from({length:12},(_,k)=>[Math.cos(k*Math.PI/6),Math.sin(k*Math.PI/6)]).flat()""")
    change("if(balance==='line207')return {api,solve169};","if(balance==='line207')return {api,solve169,send398};")
    change(' function coupled369(mode){',(here/'send398.js').read_text()+' function coupled369(mode){')
    change('  cloth331.shell(n,inward[0],inward[1],passes,seamPasses,Math.cos(limit),+finish,+exact263);',"""  const bound=Math.cos(limit),params=f=>[n,f,inward[f],passes,bound,+finish,+exact263];
  const second=shellBuffers333[1].subarray(0,10*n);
  const done=weave('line207').send398('wall',params(1),values=>values.set(second),
   ()=>cloth331.interior398(...params(0)),values=>second.set(values.subarray(0,10*n)));
  if(done===false)cloth331.interior398(...params(0));
  if(!done)cloth331.interior398(...params(1));
  cloth331.shell(n,inward[0],inward[1],0,seamPasses,bound,+finish,+exact263);""")
    change(' function relax212(){',(here/'face398.js').read_text()+' function relax212(){')
    for args in ['2','3,true','3,true,true']:
        change('  for(let f=0;f<2;f++)fold212(draw154[f],rest[f],dirs172[f],thickness172[f],inward171[f],'+args+');',
               '  paired398('+args+');')
    tail=tail.replace('window.sleeveStats335??={','window.sleeveStats335??={fold398:0,wall398:0,local398:0,wait398:0,')
    mark='   stats335.remote369+='
    release.require(tail.count(mark)==1,'Missing helper stats')
    tail=tail.replace(mark,"""   stats335.fold398+=data.pose[29];stats335.wall398+=data.pose[30];
   stats335.local398+=data.pose[31];stats335.wait398+=data.pose[32];
"""+mark)
    return head+worker+tail


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
