"""Keep the 18 sleeve turns and six path corrections in the existing Wasm buffer."""
import perf329
import perf333
from perf329 import release

room=release.BASE/'perf334'
port=19144


def compile_cloth():
    return perf329.compile_strip(room,'shell333.c',
        ',--export=layout,--export=foldCapacity,--export=fold'
        ',--export=panelLimit,--export=faceLimit,--export=panelBuffer,--export=panel'
        ',--export=pointLimit,--export=pieceLimit,--export=vertexBuffer,--export=pieceBuffer,--export=rings'
        ',--export=sleeve,--export=circle,--export=shell')


def transform(source,binary):
    src=perf333.transform(source,binary)
    before='for(let k=0;k<18;k++){turn163(draw154,.20);weave(true);if(k%3===2)paths()}'
    release.require(src.count(before)==1 and 'paths();trace163("woven");'+before in src,'Weave sequence changed')
    start=src.index(' function turn163(')
    end=src.index(' const contact185=',start)
    helper=""" const turns334=window.turnStats334??={jobs:0,balances:0,paths:0};
 const weighted334=span163.map(values=>{
  const vertices=[];
  for(let r=17;r<=40;r++)for(let c=25;c<W;c++){
   const i=r*W+c,weight=1-smooth26(.04,.23,values[i]);
   if(weight!==0)vertices.push({index:i*3,weight});
  }
  return vertices;
 });
 function turnBuffered334(solve169){
  hinge163.setScalar(0);
  for(const {buf} of solve169){
   hinge163.addScaledVector(local163.fromArray(buf,3*(N-1-W*13)),.25);
   hinge163.addScaledVector(local163.fromArray(buf,3*(N-1-24)),.25);
  }
  force163.fromArray(solve169[0].buf,3*(N-1)).sub(hinge163);
  const length=force163.length();
  if(length<.001)return;
  force163.divideScalar(length);
  axis163.crossVectors(force163,axis164);
  const sine=axis163.length();
  if(sine<1e-6)return;
  const angle=Math.atan2(sine,force163.dot(axis164))*.20;
  axis163.divideScalar(sine);
  for(let f=0;f<2;f++){
   const buf=solve169[f].buf;
   for(const {index,weight} of weighted334[f]){
    local163.fromArray(buf,index).sub(hinge163).applyAxisAngle(axis163,angle*weight);
    local163.add(hinge163).toArray(buf,index);
   }
  }
 }
 function turnsInPlace334(){
  // The preceding full paths() populated every column and the non-hinge
  // weights. Neither balance nor pair207 changes the path configuration.
  const {api,solve169}=weave('line207');
  for(let k=0;k<18;k++){
   turnBuffered334(solve169);
   api.balance();
   if(k%3===2)for(let c=0;c<W;c++)api.pair207(c,0);
  }
  for(let f=0;f<2;f++)for(let i=0;i<N;i++)draw154[f][i].fromArray(solve169[f].buf,3*i);
  turns334.jobs++;turns334.balances+=18;turns334.paths+=6;
 }
"""
    return (src[:start]+helper+src[end:]).replace(before,'turnsInPlace334();')


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
