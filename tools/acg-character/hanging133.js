// A world-space, stitched two-face cloth. The motion clip supplies the
// supported edges only. Moving anchors transmit velocity and acceleration
// through constraints, so there is no second support force or baked swing.
function hanging132(silk,panels){
 const V=THREE.Vector3,W=57,N=41*W,C=14,R=10;
 const rest=silk.map(q=>Array.from({length:N},(_,i)=>new V().fromBufferAttribute(q.source.attributes.position,i)));
 const fixed=[],free=[],links=[];
 const index=(r,c)=>(10+3*r)*W+4*c;
 const sheets=[];
 for(let f=0;f<2;f++){
  const sheet=[];
  for(let r=0;r<=R;r++){
   const line=[];
   for(let c=0;c<=C;c++){
    if(f&&r===R){line.push(sheets[0][r][c]);continue}
    const pin=!r||!c;
    const q={f,r,c,i:index(r,c),pin,x:new V(),v:new V(),last:new V(),start:new V(),end:new V()};
    line.push(q);(pin?fixed:free).push(q);
   }
   sheet.push(line);
  }
  sheets.push(sheet);
  function link(r,c,j,k,amount){
   const a=sheet[r][c],b=sheet[j][k];
   if(a.pin&&b.pin||f&&r===R&&j===R)return;
   const len=rest[f][index(r,c)].distanceTo(rest[f][index(j,k)]);
   if(!(len>1e-6))throw Error('Invalid sleeve cut');
   links.push({a,b,len,gain:amount/(a.pin||b.pin?1:2)});
  }
  for(let r=0;r<=R;r++)for(let c=0;c<=C;c++){
   if(r)link(r-1,c,r,c,1);
   if(c)link(r,c-1,r,c,.88);
   if(r&&c){
    link(r-1,c-1,r,c,.19);link(r-1,c,r,c-1,.19);
   }
   // Weak long chords resist a sharp kink without fixing the local angle.
   if(r>1)link(r-2,c,r,c,.045);
   if(c>1)link(r,c-2,r,c,.035);
  }
 }
 const a=new V(),b=new V(),d=new V(),u=new V(),air=new V(),wind=new V();
 function sample(sheet,r,c,out){
  const j=Math.min(R-1,Math.floor(r)),k=Math.min(C-1,Math.floor(c));
  a.lerpVectors(sheet[j][k].x,sheet[j][k+1].x,c-k);
  b.lerpVectors(sheet[j+1][k].x,sheet[j+1][k+1].x,c-k);
  return out.lerpVectors(a,b,r-j);
 }
 // Retain sub-grid material detail without reintroducing the clip's lower panel.
 const detail=rest.map(face=>{
  const grid=Array.from({length:R+1},(_,r)=>Array.from({length:C+1},(_,c)=>({x:face[index(r,c)]})));
  return face.map((pt,i)=>i<11*W?null:pt.clone().sub(sample(grid,(Math.floor(i/W)-10)/3,(i%W)/4,d)));
 });
 function project({a,b,len,gain}){
  d.subVectors(b.x,a.x);
  const length=d.length();
  if(length<1e-9)return;
  const scale=gain*(length-len)/length;
  if(!a.pin)a.x.addScaledVector(d,scale);
  if(!b.pin)b.x.addScaledVector(d,-scale);
 }
 let ready=false;
 function advance(dt){
  for(const p of panels)p.read();
  let reset=!ready||dt<0||dt>.16;
  for(const q of fixed){
   q.start.copy(q.x);
   q.end.copy(panels[q.f].base[q.i]);
   if(q.x.distanceTo(q.end)>(dt===0?.00001:.35))reset=true;
  }
  if(reset){
   for(const q of fixed)q.start.copy(q.end);
   // Start suspended from the actual skinned top. The bottom seam is shared.
   for(let c=1;c<=C;c++){
    const l=sheets[0][0][c].end,h=sheets[1][0][c].end;
    for(let f=0;f<2;f++){
     let arc=0;
     for(let r=1;r<=R;r++){
      arc+=rest[f][index(r,c)].distanceTo(rest[f][index(r-1,c)]);
      const q=sheets[f][r][c];
      q.x.lerpVectors(l,h,f+(0.5-f)*r/R);q.x.y-=arc;
      q.v.setScalar(0);
     }
    }
   }
  }
  const steps=reset?84:Math.ceil(dt*120);
  const h=reset?1/120:steps?dt/steps:0;
  // The two walls of the sleeve move a shared volume of air. Estimate
  // its translation from the mounted upper seam, excluding local twist.
  // Quadratic drag per unit mass = rho * Cd / (2 * areal density).
  const drag=1.2*1.2/(2*.08);
  const flow=sheets[0][0].map((_,c)=>{
   const v=new V();
   if(!reset&&dt>0)for(const sheet of sheets){
    const q=sheet[0][c];
    v.addScaledVector(d.subVectors(q.end,q.start),.5/dt);
   }
   return v;
  });
  for(let step=1;step<=steps;step++){
   for(const q of fixed)q.x.lerpVectors(q.start,q.end,step/steps);
   for(const q of free){
    q.last.copy(q.x);
    q.v.y-=9.81*h;
    air.copy(flow[q.c]).multiplyScalar(1-.28*q.r/R);
    wind.subVectors(q.v,air);
    q.v.copy(air).addScaledVector(wind,1/(1+h*(1.5+drag*wind.length())));
    q.x.addScaledVector(q.v,h);
   }
   for(let pass=0;pass<6;pass++){
    if(pass%2)for(let i=links.length-1;i>=0;i--)project(links[i]);
    else for(const link of links)project(link);
   }
   for(const q of free)q.v.subVectors(q.x,q.last).multiplyScalar(1/h);
  }
  if(reset)for(const q of free)q.v.setScalar(0);
  ready=true;
  for(const [f,{position,refs,base}] of panels.entries()){
   const sheet=sheets[f];
   for(let r=11;r<=40;r++)for(let c=1;c<W;c++){
    const i=r*W+c;
    sample(sheet,(r-10)/3,c/4,d);
    // Rotate the residual by the skin blend, taper to the exact top and back seams.
    const v=detail[f][i];
    u.copy(v).transformDirection(refs[i].m).multiplyScalar(v.length());
    d.addScaledVector(u,r===40?0:1).sub(base[i]);
    d.multiplyScalar(smooth26(10,13,r)*smooth26(0,4,c));
    for(const j of [i,i+N]){
     u.copy(d).applyMatrix3(refs[j].inv);
     position.setXYZ(j,position.getX(j)+u.x,position.getY(j)+u.y,position.getZ(j)+u.z);
    }
   }
  }
 }
 return advance;
}
