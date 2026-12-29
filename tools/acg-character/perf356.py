"""Run the connected skirt solve beside independent chest ray queries."""
import perf329
import perf342
import perf355
from perf329 import here,release

room=release.BASE/'perf356'
port=19166


def transform(source,binary,room=room):
    src=perf355.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('function panelWorker339(){\n let execute;', (here/'dispatch356.js').read_text()+
           'function panelWorker339(){\n let execute,api;')
    change('data:{module,ready,buffers,ticket,owner}})=>{',
           'data:{module,ready,buffers,ticket,owner,ring}})=>{\n  if(ring)return solveRing356(api,ring);')
    change('execute=finishLane339(new WebAssembly.Instance(module).exports);',
           'api=new WebAssembly.Instance(module).exports;execute=finishLane339(api);')
    change('new Blob([finishLane339.toString(),',r"new Blob([solveRing356.toString(),'\n',finishLane339.toString(),")
    change('const rows=cloth331.coupled355(count,start,passes);',
           'const rows=ring356(cloth331,count,start,passes,arguments[2]);')
    change(' function cloth290(pieces,passes){',' function cloth290(pieces,passes,rays){')
    change('&&rings332(panels,passes))return;', '&&rings332(panels,passes,rays))return;')
    change(' function finish346(view,prepared=false){',' function finish346(view,prepared=false,rays){')
    change('   cloth290(active,48);','   cloth290(active,48,rays);rays=null;')
    change(' function pressure337(finish,prepared=false,snapshot=null){',
           ' function pressure337(finish,prepared=false,snapshot=null,rays=null){')
    change('  skirts();finish?.(view,prepared);','  skirts();finish?.(view,prepared,rays);')
    change('  return ()=>pressure337(finish,true,snapshot);','  return rays=>pressure337(finish,true,snapshot,rays);')
    change('   function finish349(){','   function finish349(rays){')
    change('   if(rain)skirt?.();\n   window.phase105("skirt");',
           '   if(rain)skirt?.(rays);\n   window.phase105("skirt");')
    change('''   for(const solve of profiles105)solve();
   window.phase105("rays");
   if(overlap349)finish349();''','''   let queried356=false;
   function query356(){
    if(queried356)throw Error('Duplicate webbing queries');
    if(overlap349)window.phase105("skirt");
    for(const solve of profiles105)solve();
    window.phase105("rays");
    queried356=true;
   }
   if(overlap349)finish349(query356);
   if(!queried356)query356();''')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=perf355.panel))
