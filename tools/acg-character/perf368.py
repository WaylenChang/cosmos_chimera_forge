"""Reuse the current binary64 arm query kernel for both skirt walls."""
import perf329
import perf362
import perf365
from perf329 import here,release

room=release.BASE/'perf368'
port=19178


def transform(source,binary,room=room):
    src=perf365.transform(source,binary,room)
    start=src.index('function thigh301(view){')
    end=src.index('function mount314(',start)
    part=src[start:end]
    def change(a,b):
        nonlocal part
        release.require(part.count(a)==1,a)
        part=part.replace(a,b)
    change(' const root=tree(rows);',' const root=tree(rows);\n'+(here/'thigh368.js').read_text())
    change(' function nearest303(v,range){',' function nearest303(v,range){\n  treeReady368();')
    change('  update(){for(const [i,v] of points)read(i,v);refit(root)},','  update:update368,')
    change(' function count317(s){',' function count317(s){\n   const total368=collisions368(s);if(total368!==null)return total368;')
    change('  intersects(s){','  intersects(s){\n   const total368=collisions368(s);if(total368!==null)return total368>0;')
    src=src[:start]+part+src[end:]
    start=src.index(' function finish346(view,prepared=false,rays){')
    end=src.index(' finish346.prepare=',start)
    part=src[start:end]
    change('  if(!prepared)prepare346(view);',"""  if(!prepared)prepare346(view);
  let last368=performance.now();
  const phase368=key=>{const now=performance.now();window.thighStats368[key]+=now-last368;last368=now};""")
    for line,name in [('  routes319(view,panels);','project'),('   cloth290(active,48,rays);rays=null;','coupled'),
                      ('   const fitted339=batch339(active);','walls'),('   if(!contacts.size)break;\n   // Contact rotates','contact'),
                      ('  spread321(panels);','spread'),('  finishTrim();view.cloth86.finishHardware=finishHardware;','trim')]:
        if name=='contact':
            change(line,'   phase368("contact");\n'+line)
        else:
            prior={'spread':'recover','trim':'write'}.get(name)
            change(line,('  phase368("'+prior+'");\n' if prior else '')+line+'\n  phase368("'+name+'");')
    src=src[:start]+part+src[end:]
    part=src
    change(' function pressure337(finish,prepared=false,snapshot=null,rays=null){',
           ' function pressure337(finish,prepared=false,snapshot=null,rays=null){\n  const start368=performance.now();')
    change('  skirts();finish?.(view,prepared,rays);',"""  const end368=performance.now();
  skirts();
  if(window.thighStats368){
   window.thighStats368.pressure+=end368-start368;
   window.thighStats368.fit+=performance.now()-end368;
  }
  finish?.(view,prepared,rays);""")
    return part


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf362.compile_cloth(room,perf365.panel))
