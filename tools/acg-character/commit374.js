 // Only a complete clear first pass enters here. Each proposal is still
 // subject to the original contact check before any later stage can use it.
 function commit374(s){
  const {n,width:w,world,lining,slot339:{flag,values}}=s;
  const tail=17*n+5*s.faces331.length,mask=values[tail+1];
  if(Atomics.load(flag,0)!==0||values[tail]!==+!!s.next)throw Error('Stale wall proposal');
  stats372.parallel++;stats372.clear++;
  function set(list,offset){
   for(let i=w;i<n;i++)list[i].fromArray(values,offset+3*i);
  }
  if(mask&1){
   stats372.changed++;
   set(lining,tail+2);
   if(thigh.intersects(s)){
    set(lining,3*n);stats372.reverted++;
    // Unfold was computed against a rejected lining. Solve it again.
    unfold320(s,true);return;
   }
  }
  if(!s.next)return;
  stats347.jobs++;
  if(mask&2){
   stats347.changed++;
   set(world,tail+2+3*n);set(lining,tail+2+6*n);
   if(thigh.intersects(s)){
    set(world,0);set(lining,mask&1?tail+2:3*n);
    stats347.reverted++;
   }
  }
 }
