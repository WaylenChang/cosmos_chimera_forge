// Continuous cap in bind space. Sweep the ridge field from the part
// toward the fringe, side tie or knot. The lower edge sinks into the core.
function flow29(role,positions,colors,indices,color){
 const V=THREE.Vector3,yeh=role==='yeh_chengxi',rain=role==='amemori_sumiha';
 const center=rain?[0,1572,-25]:yeh?[0,1547,-3]:[0,1597,-5];
 const radii=rain?[112,116,112]:yeh?[125,125,129]:[112,92,126];
 const pole=new V(yeh?-.09:.07,1,rain?.48:yeh?.22:.39).normalize();
 const right=new V().crossVectors(pole,new V(0,0,1)).normalize();
 const front=new V().crossVectors(right,pole);
 const N=288,M=58,S=smooth26;
 for(let j=0;j<=M;j++)for(let i=0;i<N;i++){
  const a=2*Math.PI*i/N,t=j/M,back=(1-Math.cos(a))/2;
  const phi=.001+t*((rain?1.1:1.21)+back*(rain?.82:yeh?.60:.55));
  const sweep=rain?.72*Math.sin(a)*t:yeh?.49*Math.cos(a)*t+.15*Math.sin(4*t):.47*Math.sin(3*t)-.28*t;
  const d=pole.clone().multiplyScalar(Math.cos(phi))
   .addScaledVector(right,Math.sin(phi)*Math.sin(a+sweep))
   .addScaledVector(front,Math.sin(phi)*Math.cos(a+sweep));
  const phase=(rain?14:yeh?13:11)*a+1.24*Math.sin(3*a+2*t)+.53*Math.sin(5*a-t);
  const fade=S(0,.25,t)*(1-S(.72,1,t));
  const groove=(.5+.5*Math.cos(phase))**3;
  const fine=Math.sin(phase*3+.6*Math.sin(phase+3*t));
  const lift=(rain?9:yeh?10-6*back:11)*fade+2-7*(1-t)**5-14*t**6
    +fade*(2*Math.sin(4*a)-4*groove+.36*fine);
  positions.push(...d.toArray().map((x,k)=>(center[k]+x*(radii[k]+lift))/1000));
  const tone=.97+fade*(.04*fine-.19*groove+.055*Math.sin(phase))-.18*(1-t)**6;
  colors.push(color.r*tone,color.g*tone,color.b*tone);
  const q=j*N+i,b=j*N+(i+1)%N;
  if(j)indices.push(q-N,q,b,b,b-N,q-N);
  else if(i>0&&i<N-1)indices.push(0,i,i+1);
 }
}

// Blend only scalp-facing locks into a common light field. Leave the
// silhouette, ponytail, loose ends and bun to their local normals.
function comb29(geo,role){
 const rain=role==='amemori_sumiha',yeh=role==='yeh_chengxi';
 const S=smooth26,V=THREE.Vector3,n=geo.attributes.normal,p=geo.attributes.position;
 const radial=new V(),normal=new V();
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
  radial.set(x,(y-(rain?1.572:yeh?1.547:1.597))*(rain?1:yeh?1:1.42),z+(rain?.025:.005));
  const w=S(1.48,1.62,y)*(1-S(.139,.19,radial.length()))*(rain?1-S(1.632,1.694,y)*S(.025,.093,-z):1);
  normal.fromBufferAttribute(n,i);
  radial.normalize();
  if(normal.dot(radial)>-.15){
   normal.lerp(radial,w*.47).normalize();
   n.setXYZ(i,normal.x,normal.y,normal.z);
  }
 }
 n.needsUpdate=true;
}

// Warp in bind space so neighboring material primitives and highlights
// share the same displacement at a seam.
function shape29(geo,role){
 const p=geo.attributes.position,S=smooth26;
 for(let i=0;i<p.count;i++){
  let x=p.getX(i),y=p.getY(i),z=p.getZ(i);
  if(role==='roen'){
   const side=S(.058,.103,Math.abs(x))*S(1.547,1.613,y)*(1-S(.044,.096,z));
   const root=side*(1-S(.102,.145,Math.hypot(x,z)));
   x*=1-.175*root;
   y+=.012*root;
   z+=.014*root;
  }else if(role==='yeh_chengxi'){
   const arc=S(.032,.098,-z)*(1-S(.114,.166,Math.abs(x)))*S(1.425,1.55,y)*(1-S(1.55,1.68,y));
   const a=-.32*arc;
   [x,z]=[x*Math.cos(a)+z*Math.sin(a),z*Math.cos(a)-x*Math.sin(a)];
   y-=.009*arc;
  }else{
   const sweep=S(1.569,1.65,y)*(1-S(1.65,1.70,y))*(1-S(.04,.104,z))*S(.035,.095,Math.abs(x));
   x*=1-.076*sweep;
   y+=.009*sweep;
   z-=.013*sweep;
  }
  // Fan the low ends away from the collar, leaving the scalp unchanged.
  const loose=(1-S(1.37,1.475,y))*S(.051,.117,Math.hypot(x,z));
  x*=1+.068*loose;
  z+=.008*loose*Math.tanh(z/.04);
  p.setXYZ(i,x,y,z);
 }

 comb29(geo,role);
 return p.clone();
}




// Displace along the tangent near the skull. Free ends keep the full
// spring vector. The smooth transition avoids a hinge at the ear.
function swing29(v,offset,weight,role,normal){
 const rx=role==='roen'?.088:role==='yeh_chengxi'?.103:.096;
 normal.set(v.x,(v.y-1.535)*.82,v.z);
 const distance=normal.length();
 normal.normalize();
 const free=smooth26(rx-.005,rx+.041,distance);
 const projected=offset.dot(normal);
 v.addScaledVector(offset,weight);
 v.addScaledVector(normal,-weight*(1-free)*projected);
}
