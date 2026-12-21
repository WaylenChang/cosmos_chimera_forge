// Open the blouse below the scarf knot. Share the actual skinned blouse
// vertices with the navy band, including when the pack compresses the cloth.
function front63(find,cleanup){
 const shirt=find('Blouse'),stripe=find('Selvedge');
 const original=shirt.geometry,g=original.clone(),p=g.attributes.position;
 const source=original.attributes.position,N=96,knot=9;
 if(p.count!==22*N||g.index.count!==4220*3||stripe.geometry.attributes.position.count!==960)
  throw Error('Unexpected sailor top layout');
 const index=(r,c)=>r*N+(c+N)%N;
 const edge=[.017,.020,.024,.027,.031,.034,.037,.040,.042,.044,.046,.048];
 for(let r=knot+1;r<22;r++)for(const sign of [-1,1]){
  const x=c=>sign*source.getX(index(r,sign*c));
  let c=1;
  const target=edge[r-knot-1];
  while(c<16&&x(c)<target)c++;
  if(x(c)<target)throw Error('Missing front arc');
  const start=c-1+(target-x(c-1))/(x(c)-x(c-1));
  for(let j=1;j<20;j++){
   const t=start+(20-start)*(j-1)/19,lo=Math.floor(t),f=t-lo;
   const a=index(r,sign*lo),b=index(r,sign*(lo+1)),dst=index(r,sign*j);
   const blend=read=>read(a)*(1-f)+read(b)*f;
   const lift=.004*(1-(j-1)/19)**3;
   p.setXYZ(dst,blend(i=>source.getX(i)),blend(i=>source.getY(i)),blend(i=>source.getZ(i))+lift);
  }
 }
 const ids=[];
 for(let r=0;r<21;r++)for(let j=0;j<N;j++){
  const a=index(r,j),b=index(r,j+1);
  if(r>=knot&&(j===0||j===N-1)){
   if(r===knot)ids.push(a,(j===0?b:a)+N,b);
   continue;
  }
  ids.push(a,a+N,b+N,a,b+N,b);
 }
 // Retain the upper construction and discard the flat closure across the hem.
 const old=g.index.array;
 for(let i=0;i<old.length;i+=3)if(Math.max(old[i],old[i+1],old[i+2])<N)ids.push(old[i],old[i+1],old[i+2]);
 g.setIndex(ids);g.computeVertexNormals();g.computeBoundingSphere();
 shirt.geometry=g;
 cleanup.push(()=>{if(shirt.geometry===g)shirt.geometry=original;g.dispose()});
 return ()=>{
  const live=shirt.geometry,all=live.index.array,white=[],blue=[];
  for(let i=0;i<all.length;i+=3){
   const row=Math.floor(Math.min(all[i],all[i+1],all[i+2])/N);
   (row>=16&&row<18?blue:white).push(all[i],all[i+1],all[i+2]);
  }
  if(blue.length!==2*(N-2)*6)throw Error('Invalid trim coverage');
  const base=stripe.geometry,band=new THREE.BufferGeometry();
  for(const [key,attr] of Object.entries(live.attributes))band.setAttribute(key,attr);
  // Keep the complete support for normal updates after strap pressure.
  const surface=live.index;
  live.setIndex(white);band.setIndex(blue);stripe.geometry=band;
  live.computeVertexNormals=function(){
   const visible=this.index;
   this.index=surface;
   try{THREE.BufferGeometry.prototype.computeVertexNormals.call(this)}
   finally{this.index=visible}
  };
  cleanup.push(()=>{if(stripe.geometry===band)stripe.geometry=base;band.dispose()});
 };
}
