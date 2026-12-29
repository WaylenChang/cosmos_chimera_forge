"""Reuse the current accessory batch's double matrices and fit trim on the same tick."""
import perf329
import perf339
import perf342
import perf350
from perf329 import here,release

room=release.BASE/'perf353'
port=19163


def panel(folder):
    return perf339.compile_cloth(folder,'trim353.c',
        ',--export=rays347,--export=unfold347,--export=edges353,--export=fit353')


def transform(source,binary,room=room):
    src=perf350.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('function piping313(item){',(here/'trim353.js').read_text()+'function piping313(item){')
    change(' return {points,fit(){\n  for(let k=0;k<120;k++){',''' const solve353=trim353(points,edges,true);
 return {points,fit(){
  if(!window.baseline329){
   if(solve353){solve353();return}
   trimStats353.fallback++;
  }
  for(let k=0;k<120;k++){''')
    change(' function finish230(piece){',' function finish230(piece,record=null){')
    change('   piece.grid230=grid={vertices,refs,edges,ids,index:g.index};',
           '   piece.grid230=grid={vertices,refs,edges,ids,index:g.index,solve353:trim353(vertices,edges,false)};')
    change('    frame.forward.copy(skin(piece,i));','''    if(record){
     if(record.piece!==piece||record.ids!==ids)throw Error('Accessory batch mismatch');
     frame.forward.fromArray(window.batch98.data,record.map[i]);
     trimStats353.matrices++;
    }else frame.forward.copy(skin(piece,i));''')
    change('  let initialPeak=0,initialEnergy=0;', '''  if(grid.solve353&&!window.baseline329){
   if(!grid.solve353())return;
  }else{
  if(!window.baseline329)trimStats353.fallback++;
  let initialPeak=0,initialEnergy=0;''')
    change('  if(bestPeak===initialPeak)return;','  if(bestPeak===initialPeak)return;\n  }')
    change('    for(const piece of pieces)if(piece.m.visible){','''    const original353=window.baseline329;
    for(const record of window.batch98.layout.parts)if(record.piece.m.visible){
     const piece=record.piece;''')
    change('     finish230(piece);p.needsUpdate=true;normals94(g);\n    }\n    view.cloth86?.finishHardware?.();',
           '''     finish230(piece,original353?null:record);p.needsUpdate=true;normals94(g);
    }
    view.cloth86?.finishHardware?.();''')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=panel))
