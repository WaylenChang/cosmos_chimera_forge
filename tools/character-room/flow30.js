// Slopes in the head frame, sampled at 30 degree intervals from the nape.
// Keep a compliant outer layer so locks retain volume over the inner wrap.
function wrap30(p,role){
 const S=smooth26,roen=role==='roen',yeh=role==='yeh_chengxi';
 const profile=roen?[
  [62,60,58,64,85,96,99],[85,84,81,78,88,99,108],
  [99,97,92,84,94,100,108],[102,102,97,88,96,101,104]
 ]:yeh?[
  [44,45,51,65,109,128,129],[48,55,74,95,118,131,131],
  [67,77,90,104,123,130,130],[76,85,97,108,125,130,130]
 ]:[
  [70,70,74,80,88,99,105],[96,95,91,89,95,100,110],
  [103,103,100,96,99,103,105],[106,106,104,101,102,103,104]
 ];
 for(let i=0;i<p.count;i++){
  let x=p.getX(i),y=p.getY(i),z=p.getZ(i);
  const back=1-S(-.05,.036,z),side=S(.05,.116,Math.abs(x));
  if(roen)y+=.036*back*(1-S(1.44,1.535,y));
  else if(yeh)y+=.017*back*(1-S(1.4,1.493,y));
  else{
   const end=1-S(1.365,1.463,y);
   z+=.026*end*S(.01,.054,z);
   x*=1+.15*end;
  }
  // Let the cheek locks drape over the shoulder straps. Keep the
  // free tail on the outside of the raised sailor collar.
  if(!roen){
   const front=S(.022,.055,z)*(1-S(1.42,1.515,y));
   z+=front*(yeh?.025:.029);
   y+=front*(yeh?.021:.033);
   if(yeh){
    const tail=S(.084,.138,x)*(1-S(-.045,.005,z))*(1-S(1.41,1.525,y));
    x+=.033*tail;
    z-=.021*tail;
   }
  }
  const r=Math.hypot(x,z),u=Math.atan2(Math.abs(x),-z)*6/Math.PI;
  const a=Math.min(5,Math.floor(u)),v=Math.max(0,Math.min(3,(y-1.45)/.03)),b=Math.min(2,Math.floor(v));
  const row=j=>profile[j][a]+(profile[j][a+1]-profile[j][a])*(u-a);
  const radius=(row(b)+(row(b+1)-row(b))*(v-b)+3)*.001;
  const fade=S(1.398,1.454,y)*(1-S(1.551,1.59,y));
  const d=radius-r;
  const out=.5*(d+Math.hypot(d,.009))*fade;
  const scale=1+out/Math.max(.014,r);
  x*=scale;z*=scale;
  // Sweep around the ear, then return under the occiput.
  const bend=S(1.46,1.55,y)*(1-S(1.55,1.658,y))*side;
  const angle=(roen?.14:yeh?.085:.115)*bend*Math.sign(x);
  if(z<.09){
   const q=angle*(1-S(.015,.09,z));
   [x,z]=[x*Math.cos(q)-z*Math.sin(q),z*Math.cos(q)+x*Math.sin(q)];
  }
  p.setXYZ(i,x,y,z);
 }
}

function finish30(v,role,hat){
 const S=smooth26,roen=role==='roen',yeh=role==='yeh_chengxi';
 if(roen&&hat!=='off'){
  const w=S(1.543,1.636,v.y);
  v.x*=1-.21*w;v.z*=1-.28*w;
  v.y-=w*(.017+.65*Math.max(0,v.y-1.68));
 }else if(!roen&&!yeh&&hat==='alternate'){
  const w=S(1.555,1.666,v.y);
  v.x*=1-.29*w;v.z*=1-.56*w;
  v.y-=w*(.012+.68*Math.max(0,v.y-1.656));
 }else if(yeh&&hat!=='off'){
  const tie=S(.112,.14,v.x)*(1-S(.028,.085,Math.abs(v.z+.033)))*S(1.593,1.642,v.y);
  v.x+=.014*tie;
  // The sailor cap slopes up toward the forehead. Round the fold
  // beneath its lower rim without pulling the side tie into the head.
  const h=v.y-.42*v.z;
  const t=S(1.51,1.596,h)*(1-S(.122,.142,Math.abs(v.x)));
  const r=Math.hypot(v.x,v.z+.018);
  const excess=r-.108;
  const scale=1-t*(1-S(.07,.108,v.z))*.5*(excess+Math.hypot(excess,.006))/Math.max(.01,r);
  v.x*=scale;v.z=(v.z+.018)*scale-.018;
  const d=v.y-.42*v.z-1.599;
  v.y-=t*.5*(d+Math.hypot(d,.009));
 }
 return v;
}

// Share the lighting direction across overlapping locks without welding
// the ends. Fine curved highlights follow the bind pose through movement.
function light30(mesh,role){
 const prior=mesh.material,mat=prior.clone(),g=mesh.geometry;
 const p=g.attributes.position,n=g.attributes.normal,V=THREE.Vector3;
 const normal=new V(),radial=new V(),S=smooth26;
 const tones=[];
 const palette=role==='roen'?[.29,.148,.14]:role==='yeh_chengxi'?[.049,.03,.048]:[.078,.034,.078];
 const base=prior.color.toArray();
 const tinted=/^(Lock|Silk_lock)/.test(mesh.name)&&!/(blond|Persimmon|ffdaaf|gold)/i.test(prior.name)&&base[0]<.55;
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
  const w=S(1.43,1.515,y)*(1-S(1.61,1.695,y))*(1-S(.145,.181,Math.hypot(x,z)))*(1-S(.037,.113,z));
  normal.fromBufferAttribute(n,i);
  radial.set(x,(y-(role==='roen'?1.578:1.552))*.92,z+.006).normalize();
  if(normal.dot(radial)>-.4)normal.lerp(radial,w*.53).normalize();
  n.setXYZ(i,normal.x,normal.y,normal.z);
  const a=Math.atan2(x,-z),phase=34*a+Math.sin(8*a+12*y)+Math.sign(x)*Math.sin(21*y)*3.7;
  const l=1+w*(.055*Math.cos(phase)+.034*Math.sin(phase*2));
  for(let j=0;j<3;j++)tones.push(l*(1+(tinted?.75*w:0)*(palette[j]/Math.max(.01,base[j])-1)));
 }
 g.setAttribute('color',new THREE.Float32BufferAttribute(tones,3));
 // Evaluate the fine grooves per fragment to avoid broad triangles
 // breaking up the highlights on sparsely sampled tips.
 mat.onBeforeCompile=shader=>{
  shader.vertexShader='varying vec3 lockBind;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlockBind=position;');
  shader.fragmentShader='varying vec3 lockBind;\n'+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
    vec3 h30=lockBind;
    float a30=atan(h30.x,-h30.z);
    float w30=smoothstep(1.42,1.50,h30.y)*(1.-smoothstep(1.622,1.69,h30.y))*(1.-smoothstep(.045,.115,h30.z));
    float f30=38.*a30+2.*sin(a30*4.+h30.y*16.)+sign(h30.x)*6.*sin((h30.y-1.52)*15.);
    float valley30=pow(.5+.5*cos(f30),9.);
    diffuseColor.rgb*=1.+w30*(.058*sin(f30)-.154*valley30+.029*sin(f30*3.+sin(a30*8.)));
  `);
 };
 mat.vertexColors=true;mesh.material=mat;
 return ()=>{if(mesh.material===mat)mesh.material=prior;mat.dispose()};
}




