"""Keep fixed sleeve pattern distances out of the shared tip iteration."""
import perf329
import perf372
import perf387
import perf389
import perf391
from perf329 import release

room=release.BASE/'perf392'
port=19202


def panel(folder,source='surface392.c'):
    return perf372.panel(folder,source,',--export=sweep373,--export=resume387,--export=frames357,--export=cut384,--export=write384')


def transform(source,binary,room=room):
    src=perf387.add_prefix(perf391.transform(source,binary,room))
    start=src.index(' function surface154(){')
    end=src.index(' const strips153=',start)
    ref=src[start:end]
    fast=ref.replace(' function surface154(){',""" function build392(){
  const blend=new Float64Array(N),tip=new Float64Array(41),span=new Int32Array(41);
  for(let r=0;r<=40;r++){
   tip[r]=smooth26(3,40,r);
   span[r]=3+Math.round(3*(1-smooth26(8,25,r)));
   for(let c=0;c<W;c++)blend[r*W+c]=1-smooth26(12,28,c)*smooth26(20,29,c+10*(1-smooth26(14,32,r)));
  }
  const paths=rest.map((cut,f)=>{
   const edges=new Float64Array(N),total=new Float64Array(W),residual=new Float64Array(N);
   for(let i=W;i<N;i++){
    edges[i]=cut[i].distanceTo(cut[i-W]);
    total[i%W]+=edges[i];
    if(detail[f][i])residual[i]=detail[f][i].length()*smooth26(0,4,i%W);
   }
   return {edges,total,residual};
  });
  return {blend,tip,span,paths};
 }
 let constants392;
 function surface154(){
  if(window.baseline329)return original392();
  const {blend,tip,span,paths}=constants392??=build392();
  stats335.surfaces392++;
  normal.crossVectors(across,fore);
  const turn=Math.max(-1.3,Math.min(1.3,Math.atan2(across.y,normal.y)))*smooth26(.2,.8,Math.hypot(fore.x,fore.z));""")
    def change(a,b):
        nonlocal fast
        release.require(fast.count(a)==1,a)
        fast=fast.replace(a,b)
    a=fast.index('   normal.crossVectors(across,fore);')
    b=fast.index('   for(const [f,{base}]',a)
    fast=fast[:a]+"""   const roll=turn*smooth26(36,56,c);
   const amount=.50;
"""+fast[b:]
    change('residual.length()*smooth26(0,4,c)','paths[f].residual[i]')
    change('const h=3+Math.round(3*(1-smooth26(8,25,r)));','const h=span[r];')
    change('setLength(cut[i].distanceTo(cut[i-W]))','setLength(paths[f].edges[i])')
    change('   if(!ease)break;','   if(ease){')
    change('let target=0,actual=0;', 'const target=paths[f].total[c];let actual=0;')
    change('delta154,(f?-1:1)*smooth26(3,40,r)','delta154,(f?-1:1)*tip[r]')
    change('      target+=cut[i].distanceTo(cut[i-W]);\n','')
    change('      actual+=face[i].distanceTo(face[i-W]);','      if(pass!==4)actual+=face[i].distanceTo(face[i-W]);')
    change('if(pass===4){error+=(f?-1:1)*(actual-target);continue;}','if(pass===4)continue;')
    a=fast.index('   if(Math.abs(error)<.0003)')
    b=fast.index('   for(let f=0;f<2;f++)for(let r=4;',a)
    fast=fast[:a]+'   }\n'+fast[b:]
    change('1-ease*smooth26(20,29,c+10*(1-smooth26(14,32,r)))','blend[i]')
    src=src[:start]+ref.replace('function surface154()', 'function original392()')+fast+src[end:]
    return src.replace('window.sleeveStats335??={rows:0','window.sleeveStats335??={surfaces392:0,rows:0')


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf389.compile_cloth(room,panel))
