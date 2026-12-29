"""Compare intermediate lining and upper-arm responses on every actual call."""
import subprocess
import test335
from perf359 import room,release


def program():
    test335.room=room
    src=test335.program()
    start=src.index(' function support172(){',src.index('function worker335('))
    end=src.index(' function original359()',start)
    body=src[start:end].replace('function support172()', 'function fused359()')
    check=""" let calls359=0;
 function support172(){
  if(ids172.length>32768)throw Error('Inactive fused path');
  const inputs=draw154.map(face=>face.map(p=>p.clone()));
  original359();
  const expected=[draw154,dirs172].map(grid=>grid.map(face=>face.map(p=>p.clone())));
  for(let f=0;f<2;f++)for(let i=0;i<N;i++)draw154[f][i].copy(inputs[f][i]);
  binned226=false;
  fused359();
  for(const [g,grid] of [draw154,dirs172].entries()){
   for(let f=0;f<2;f++)for(let i=0;i<N;i++)for(const axis of ['x','y','z']){
    if(!Object.is(expected[g][f][i][axis],grid[f][i][axis]))
     throw Error('Lining mismatch '+[calls359,g,f,i,axis].join('/'));
   }
  }
  calls359++;
 }
"""
    src=src[:start]+body+check+src[end:]
    hook='   store335(data.out,draw154);'
    release.require(src.count(hook)==1,'Worker output hook')
    return src.replace(hook,"   if(!calls359)throw Error('No lining solve');calls359=0;"+hook)


if __name__=='__main__':
    subprocess.run(['node','-',release.BASE/'rain82cloth293/bowShots/result.json',room/'strip329.wasm','13'],
                   input=program().encode(),check=True,
                   creationflags=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0))
