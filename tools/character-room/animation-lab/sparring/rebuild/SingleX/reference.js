// Keep the W comparison on its own queue and recovery curves. Match only
// the end of the comparison interval if the two transfers differ in length.
function referenceX(v,time,advance=false){
 const ref=flow.ref, clips=v.row.clips, from=ref.fromW||0;
 const id='sq_'+S.role+'__'+flow.destination, cut=flow.combo?clips[id]:null;
 const segments=[[S.role,from,cut?cut.depart:clips[S.role].frames-1]];
 if(cut)segments.push([id,0,cut.frames-1]);
 else for(const part of flow.parts.slice(1))segments.push([part.id,0,clips[part.id].frames-1]);
 const length=segments.reduce((n,[id,a,b])=>n+(b-a)/120,0);
 let t=time;
 if(length>S.duration&&length>0)t*=length/S.duration;
 const origin=ref.offset.clone();
 for(const seg of segments){
  const [key,a,b]=seg,duration=(b-a)/120,clip=clips[key];
  if(!advance&&(t<duration||seg===segments.at(-1))){
   v.row.expand(key);bindPart(v,key);v.root.position.copy(origin);
   v.el.querySelector('p').textContent=clip.label;
   return [(a/120)+Math.min(duration,Math.max(0,t)),clip.duration];
  }
  if(b===clip.frames-1)origin.add(new T.Vector3().fromArray(clip.delta));
  t-=duration;
 }
 if(advance){ref.offset.copy(origin);ref.fromW=cut?cut.resume:0}
}
