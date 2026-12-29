"""Share two existing panel workers with current sleeve solves via MessagePort."""
import perf329
import perf369
import perf370
import perf372
import perf379
import perf380
from perf329 import here,release

room=release.BASE/'perf383'
port=19193


def compile_cloth():
    path=room/'solver383.c'
    library=(here/'weave369.c').read_text()
    release.require(library.startswith('#include "weave342.c"\n'),'Unexpected helper entry')
    path.write_text(perf379.generate()+'\n'+library.split('\n',1)[1])
    return perf370.compile_cloth(room,perf372.panel,path)


def transform(source,binary):
    return share(perf380.transform(source,binary,room))


def share(src):
    src=perf369.add_panel(src)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    start=src.index(' function inner369(){')
    end=src.index(' const flag369=',start)
    inner=src[start:src.index(' function start369(){',start)]
    src=src[:start]+' const lane369=self.port383;\n'+src[end:]
    change(' lane369.postMessage({kernel,',' lane369?.postMessage({kernel,')
    change('function panelWorker339(){', 'function panelWorker339(){\n'+inner.replace('function inner369()','function inner369(self)'))
    change('self.onmessage=({data:{module,ready,buffers,ticket,owner,ring}})=>{',
        """self.onmessage=({data:{module,ready,buffers,ticket,owner,ring,port383}})=>{
  if(port383){
   self.face383?.close();
   self.face383=port383;
   inner369(port383);return;
  }""")
    change('self.onmessage=({data:{ticket,config,warm}})=>{',
           """self.onmessage=({data:{ticket,config,warm,port383}})=>{
  if(port383){self.port383=port383;return}""")
    change(' const record={worker,owner:null};',""" // Current sleeve work precedes every panel/ring dispatch. Each side
 // owns a port and a separate solver instance, even after a remount.
 const helper=finishPool339[side==='Left'?0:1]?.worker;
 if(helper){
  const {port1,port2}=new MessageChannel();
  helper.postMessage({port383:port1},[port1]);
  worker.postMessage({port383:port2},[port2]);
 }
 const record={worker,owner:null};""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
