 // Measure both walls at the rendered triangle centroids, using common
 // vertex order on the inside and outside so a fold has negative dot.
 const wallStats=new WeakMap();
 function measureWalls(q,pts){
  const N=2337,d=new V(),e=new V(),n=new V(),m=new V(),offset=new V();
  const cut=q.source.attributes.position;
  let area=0,rest=0,count=0,opposed=0,thin=0,reversed=0;
  const a=new V(),b=new V(),c=new V();
  for(const geo of [q.geo,q.binding]){
   const ids=geo.index.array;
   for(let v=0;v<ids.length;v+=3){
    const i=ids[v],j=ids[v+1],k=ids[v+2];
    if(Math.max(i,j,k)>=N)continue;
    a.fromBufferAttribute(cut,i);b.fromBufferAttribute(cut,j);c.fromBufferAttribute(cut,k);
    rest+=m.crossVectors(d.subVectors(b,a),e.subVectors(c,a)).length();
    n.crossVectors(d.subVectors(pts[j],pts[i]),e.subVectors(pts[k],pts[i]));
    const mag=n.length();
    if(mag<1e-12)throw Error('Degenerate sleeve face');
    area+=mag;
    m.crossVectors(d.subVectors(pts[j+N],pts[i+N]),e.subVectors(pts[k+N],pts[i+N]));
    if(n.dot(m)<0)opposed++;
    offset.setScalar(0);
    let gap=0;
    for(const index of [i,j,k]){
     d.subVectors(pts[index],pts[index+N]);
     offset.add(d);gap+=d.length();
    }
    const projection=offset.dot(n)/mag;
    if(projection<0)reversed++;
    if(projection<gap*.5)thin++;
    count++;
   }
  }
  if(count!==4480||!Number.isFinite(area/rest))throw Error('Incomplete sleeve sample');
  wallStats.set(q,{count,opposed,thin,reversed,areaPct:100*(area/rest-1)});
 }
