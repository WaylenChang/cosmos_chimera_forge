 // Solve each continuous strip from one sewn edge around the hem to
 // the other. The tridiagonal system couples lengths, leaving hinges free.
 const strips153=[];
 if(mining)for(let c=4;c<=C;c++){
  const nodes=sheets[0].map(row=>row[c]).concat(sheets[1].slice(0,R).reverse().map(row=>row[c]));
  const edges=[];
  for(let j=0;j<2*R;j++){
   const a=nodes[j],b=nodes[j+1],face=rest[j<R?0:1];
   edges.push({a,b,len:face[a.i].distanceTo(face[b.i]),dir:new V(),off:0,x:0,inv:0});
  }
  strips153.push({edges,c,gain:.92*smooth26(5,C,c)});
 }
 function arc153(pass){
  for(const {edges,gain,c} of strips153){
   // Let cloth slide off the supported part when the bent arm shortens
   // its surface path. Limit transfer near the shoulder attachment.
   if(pass===0)for(let f=0;f<2;f++){
    let slack=0;
    const base=panels[f].base;
    for(let i=c*4;i<startRow*W;i+=W){
     slack+=rest[f][i].distanceTo(rest[f][i+W])-base[i].distanceTo(base[i+W]);
    }
    const share=Math.max(-.012,Math.min(.012,slack))*smooth26(9,C,c)/R;
    for(let j=f*R;j<(f+1)*R;j++)edges[j].extra=share;
   }
   for(let iteration=0;iteration<(pass===5&&c>=C-2?3:1);iteration++){
   let prev=null;
   for(const e of edges){
    const len=e.dir.subVectors(e.b.x,e.a.x).length();
    e.dir.divideScalar(Math.max(1e-9,len));
    e.off=prev?-e.dir.dot(prev.dir):0;
    const diag=e.a.pin||e.b.pin?1:2;
    e.inv=1/(diag+.001-(prev?e.off*e.off*prev.inv:0));
    e.x=((pass===5?gain:gain*.25)*(e.len+e.extra-len)-(prev?e.off*prev.x:0))*e.inv;
    prev=e;
   }
   for(let j=edges.length-1;j>=0;j--){
    const e=edges[j],next=edges[j+1];
    if(next)e.x-=e.inv*next.off*next.x;
    if(!e.a.pin)e.a.x.addScaledVector(e.dir,-e.x);
    if(!e.b.pin)e.b.x.addScaledVector(e.dir,e.x);
   }
   }
  }
 }
