 }
 // Recut the rest surface once. Both faces get the identical station offset.
 const style='VARIANT',red=part==='Red skirt',panel=p.count===570;
 const spread=style!=='B',reserve=style!=='A'&&panel&&!red;
 const width=panel?15:p.count===1458?27:0;
 const point=i=>new THREE.Vector3().fromBufferAttribute(p,i);
 function measure(){
  const n=p.count/2,w=width;
  let area=0,hem=0;
  for(let i=w;i<n;i++)if(i%w){
   const a=point(i-w-1),b=point(i-w),c=point(i-1),d=point(i);
   area+=new THREE.Triangle(a,b,c).getArea()+new THREE.Triangle(b,c,d).getArea();
   if(i>=n-w)hem+=c.distanceTo(d);
  }
  return [area,hem];
 }
 const before=panel?measure():null;
 const n=width?p.count/2:p.count;
 for(let i=0;i<n;i++){
  const a=point(i),drop=1.071-a.y;
  if(drop<=0||width&&i<width)continue;
  const r=Math.hypot(a.x,a.z),t=S(drop,0,.10)*drop/.27;
  if(r<.045)continue;
  // Keep the first row sewn. Pivot the flare by taking up vertical length.
  const radial=spread?t*(red?.013:.019):0;
  const slope=.208*(a.x/r)**2+.139*(a.z/r)**2;
  const lift=drop-Math.sqrt(drop*drop-2*slope*drop*radial-radial*radial);
  const c=i%15;
  const fold=reserve?t*(c<=6?.010*Math.sin(Math.PI*c/6):0):0;
  const offset=new THREE.Vector3(a.x/r*(radial+fold),lift,a.z/r*(radial+fold));
  for(let j=i;j<p.count;j+=n){
   const b=point(j).add(offset);
   p.setXYZ(j,b.x,b.y,b.z);
  }
 }
 if(panel){
  (window.cut323??={})[mesh.name]={part,before,after:measure()};
