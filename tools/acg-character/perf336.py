"""Factor the shared prefix of the pressure and refined contact trials."""
import perf329
import perf333
from perf329 import release

room=release.BASE/'perf336'
port=19146


def compile_cloth():
    return perf333.compile_cloth(room)


def transform(source,binary):
    src=perf333.transform(source,binary)
    marker=' function route185(){'
    start=src.index('weave(false,true);paths();trace163("woven");')
    end=src.index("weave('coupled',false,recover206,extra285);",start)
    steps=src[start:end]
    # Joints, grain, support transforms and the bend axis are immutable during
    # this one evaluation. Compare all mutable inputs after each actual wrap.
    helper=""" const stats336=window.prefixStats336??={solved:0,shared:0};
 const slots336=[];
 let used336=0;
 function same336(before){
  let j=0;
  for(let f=0;f<2;f++)for(let i=0;i<N;i++){
   const p=draw154[f][i],q=planes162[f][i];
   if(!Object.is(before[j++],p.x)||!Object.is(before[j++],p.y)||!Object.is(before[j++],p.z)||
      !Object.is(before[j++],q.x)||!Object.is(before[j++],q.y)||!Object.is(before[j++],q.z)||
      !Object.is(before[j++],q.bound??NaN))return false;
  }
  return true;
 }
 function prefix336(){
  const trace=!!window.trace163||!!window.baseline329;
  if(!trace)for(let k=0;k<used336;k++){
   const {before,after}=slots336[k];
   if(!same336(before))continue;
   weave('line207',true);
   for(let f=0;f<2;f++)for(let i=0;i<N;i++)draw154[f][i].fromArray(after,3*(f*N+i));
   stats336.shared++;
   return;
  }
  const slot=!trace&&used336<12?(slots336[used336]??={before:new Float64Array(14*N),after:new Float64Array(6*N)}):null;
  if(slot)for(let f=0;f<2;f++)for(let i=0;i<N;i++){
   const j=(f*N+i)*7,q=planes162[f][i];
   draw154[f][i].toArray(slot.before,j);q.toArray(slot.before,j+3);slot.before[j+6]=q.bound??NaN;
  }
  STEPS336
  stats336.solved++;
  if(slot){
   for(let f=0;f<2;f++)for(let i=0;i<N;i++)draw154[f][i].toArray(slot.after,3*(f*N+i));
   used336++;
  }
 }
"""
    src=src[:start]+'prefix336();'+src[end:]
    release.require(src.count(marker)==1,'Route drift')
    src=src.replace(marker,helper.replace('STEPS336',steps)+marker)
    src=src.replace('trace163("surface");select206();refine285();',
                    'trace163("surface");used336=0;select206();refine285();used336=0;')
    release.require(src.count('used336=0;')==3,'Scope drift')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
