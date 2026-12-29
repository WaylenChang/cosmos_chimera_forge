"""Accelerate the paired sleeve wall and seam director search."""
import perf329
import perf332
from perf329 import release

room=release.BASE/'perf333'
port=19143


def compile_cloth(room=room):
    return perf329.compile_strip(room,'shell333.c',
        ',--export=layout,--export=foldCapacity,--export=fold'
        ',--export=panelLimit,--export=faceLimit,--export=panelBuffer,--export=panel'
        ',--export=pointLimit,--export=pieceLimit,--export=vertexBuffer,--export=pieceBuffer,--export=rings'
        ',--export=sleeve,--export=circle,--export=shell')


def transform(source,binary):
    src=perf332.transform(source,binary)
    marker=' function shell210('
    release.require(src.count(marker)==1,'Unexpected sleeve entry')
    wrapper=""" const shellStats333=window.shellStats333??={jobs:0,fallback:0};
 const shellBuffers333=[0,1].map(f=>new Float64Array(cloth331.memory.buffer,cloth331.sleeve(f),10*cloth331.foldCapacity()));
 new Float64Array(cloth331.memory.buffer,cloth331.circle(),24).set(
  Array.from({length:12},(_,k)=>[Math.cos(k*Math.PI/6),Math.sin(k*Math.PI/6)]).flat());
 function shell210(grid,field,gauge,inward,passes,seamPasses,limit,original,finish=false,exact263=false){
  const n=grid[0].length;
  if(n<114||n%57||n>cloth331.foldCapacity()||[0,1].some(f=>Math.abs(inward[f])!==1||
     grid[f].length!==n||field[f].length!==n||gauge[f].length!==n||original[f].length!==n)){
   shellStats333.fallback++;
   return originalShell333(grid,field,gauge,inward,passes,seamPasses,limit,original,finish,exact263);
  }
  for(let f=0;f<2;f++){
   const data=shellBuffers333[f];
   for(let i=0;i<n;i++){
    const j=i*10;
    grid[f][i].toArray(data,j);field[f][i].toArray(data,j+3);
    original[f][i].toArray(data,j+6);data[j+9]=gauge[f][i];
   }
  }
  cloth331.shell(n,inward[0],inward[1],passes,seamPasses,Math.cos(limit),+finish,+exact263);
  for(let f=0;f<2;f++)for(let i=0;i<n;i++)field[f][i].fromArray(shellBuffers333[f],i*10+3);
  shellStats333.jobs++;
 }
"""
    return src.replace(marker,wrapper+' function originalShell333(')


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
