 // These exports close every ring stack with two flat caps. Keep the
 // side walls, including the ribbing, and open only the garment boundaries.
 function open62(m,width,top,bottom){
  const g=m.geometry,p=g.attributes.position,idx=g.index.array,keep=[];
  for(let j=0;j<idx.length;j+=3){
   const a=idx[j],b=idx[j+1],c=idx[j+2];
   if(top&&Math.max(a,b,c)<width)continue;
   if(bottom&&Math.min(a,b,c)>=p.count-width)continue;
   keep.push(a,b,c);
  }
  if(idx.length-keep.length!==3*(width-2)*(Number(top)+Number(bottom)))throw Error('Unexpected garment caps '+(m.userData.name||m.name));
  g.setIndex(keep);g.computeVertexNormals();
 }
 function seam62(from,a,to,b,width){
  for(const key of ['position','skinIndex','skinWeight']){
   const src=from.geometry.attributes[key],out=to.geometry.attributes[key],n=src.itemSize;
   out.array.set(src.array.subarray(a*n,(a+width)*n),b*n);
  }
  to.geometry.computeVertexNormals();
  to.geometry.computeBoundingSphere();
 }
 if(role==='roen'){
  for(const m of meshes){
   const n=(m.userData.name||m.name);
   if(n==='Collar'||n==='Jersey')open62(m,48,true,n==='Collar');
   if(n==='Undershirt'){
    reshape(m,()=>{});open62(m,48,true,false);
   }
  }
  // End the jersey at the lower rib seam. Only the collar continues up the neck.
  const shirt=find('Jersey'),g=shirt.geometry,ii=g.index.array,ids=[];
  for(let i=0;i<ii.length;i+=3)if(Math.min(ii[i],ii[i+1],ii[i+2])>=96)ids.push(ii[i],ii[i+1],ii[i+2]);
  g.setIndex(ids);
  const collar=find('Collar'),rim=collar.geometry.attributes.position,body=g.attributes.position;
  // Follow the shoulder flare of the jersey instead of pulling it into the neck.
  for(let r=0;r<6;r++){
   const a=Math.floor(r/3),f=r/3-a;
   seam62(shirt,48*Math.round(r/3),collar,48*r,48);
   for(let j=0;j<48;j++){
    const i=48*a+j;
    const p=new V().fromBufferAttribute(body,i).lerp(new V().fromBufferAttribute(body,i+48),f);
    const ease=1-r/6;
    rim.setXYZ(48*r+j,p.x*(1+.125*ease),p.y+.004*ease,p.z*(1+.065*ease));
   }
  }
  seam62(shirt,96,collar,288,48);
 }
 if(role==='yeh_chengxi'){
  const top=find('Underlayer'),hem=find('Elastic');
  // Reuse the supporting upper waist weights along the new hem.
  const source=top.geometry.attributes;
  for(const m of [top,hem]){
   const band=m===hem;
   reshape(m,()=>{});
   const {position:p,skinWeight:w,skinIndex:ids}=m.geometry.attributes;
   if(p.count!==(band?400:520))throw Error('Unexpected cropped top topology');
   for(let i=0;i<p.count;i++){
    const row=Math.floor(i/40),col=i%40;
    if(!band&&row<6)continue;
    const y=band?1.107-.015*row/9:[1.154,1.139,1.127,1.119,1.114,1.111,1.107][row-6];
    const a=240+col,b=a+40,f=(1.155-y)/.066;
    const lerp=(x,z)=>x+f*(z-x);
    const radius=band ? .958+.010*Math.sin(row*Math.PI/9):.958+.042*S(1.107,1.155,y);
    const pt=source.position;
    p.setXYZ(i,lerp(pt.getX(a),pt.getX(b))*radius,y,lerp(pt.getZ(a),pt.getZ(b))*radius);
    const k=f<.5?a:b;
    for(let j=0;j<4;j++){
     ids.array[i*4+j]=source.skinIndex.array[k*4+j];
     w.array[i*4+j]=source.skinWeight.array[k*4+j];
    }
   }
   open62(m,40,band,true);
   m.geometry.computeBoundingSphere();
  }
  seam62(top,480,hem,0,40);
 }
