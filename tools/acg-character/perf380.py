"""Enforce one presentation per live fixed step even under queued catch-up."""
import perf329
import perf377
import perf379
from perf329 import release,here

room=release.BASE/'perf380'
port=19190


def transform(source,binary,room=room):
    return schedule(perf377.transform(source,binary,room))


def schedule(src):
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change(' let timer=null;\n const wake104=',""" // A queued timer may run before the renderer gets its next opportunity.
 // Keep the current pose intact. Elapsed time accrues on the next pump.
 const pending380=-2;
 let timer=null;
 const wake104=""")
    change('if(timer!==null&&timer!==-1)clearTimeout(timer);','if(timer!==null&&timer>=0)clearTimeout(timer);')
    change('  if(!supported(views[0]))return;\n  const now=performance.now();',"""  if(!supported(views[0]))return;
  if(changed&&current===views[0]&&clip===current.clip&&clock===sim.time&&!replay&&
     !document.hidden&&focus!=='reference'&&stage.clientWidth&&stage.clientHeight){
   timer=pending380;
   return;
  }
  const now=performance.now();""")
    change('  if(changed||invalid)present(v);\n };',"""  if(changed||invalid)present(v);
  if(timer===pending380&&!changed){
   timer=-1;wake104.port2.postMessage(++token104);
  }
 };""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf379.compile_cloth(room))
