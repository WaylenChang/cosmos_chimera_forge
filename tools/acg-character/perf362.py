"""Project current waist constraints and layer contact in one exact substep."""
import base64
import subprocess
import perf329
import perf342
import perf351
import perf360
from perf329 import here,release

room=release.BASE/'perf362'
port=19172


def compile_cloth(room=room,panel=perf360.panel,source=here/'weave342.c'):
    subprocess.run([release.BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
        '-nostdlib','-O3','-ffp-contract=off','-fno-builtin',
        '-Wl,--no-entry,--export=waist351,--export=project362,--export=buffer362',
        '-o',room/'contact362.wasm',here/'contact362.c'],check=True)
    return perf342.compile_cloth(room,source,panel)


def transform(source,binary,room=room):
    src=perf351.add_waist(perf360.transform(source,binary,room))
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    wasm=base64.b64encode((room/'contact362.wasm').read_bytes()).decode()
    change((here/'waist351.js').read_text(),(here/'contact362.js').read_text().replace('BINARY362',wasm))
    change('const projectWaist=waist351(nodes,links,columns);','const projectWaist=projector362(nodes,links,columns);')
    change('  for(let pass=0;pass<6;pass++){\n   if(projection)projection(pass);\n   else if(pass%2)',
           '  if(projection)projection();\n  else for(let pass=0;pass<6;pass++){\n   if(pass%2)')
    change('projection:pose?projectWaist:null,drag:5,',
           'projection:pose?()=>projectWaist(legs,phase,h,red,closed,support,step318):null,drag:5,')
    change(' return {update,fit,support,advance318,frame318,slide318}',""" function export362(matrices,fields){
  if(arm||W!==80||H!==52||limit!==.56)throw Error('Hip contact field layout');
  hip.toArray(matrices);toWorld.toArray(matrices,16);previous322.toArray(matrices,32);
  if(fields){fields.set(prior);fields.set(field,4160)}
 }
 return {update,fit,support,advance318,frame318,slide318,export362}""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
