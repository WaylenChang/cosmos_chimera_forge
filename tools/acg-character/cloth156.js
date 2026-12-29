function solveFabric({fixed,free,links,steps,h,reset,drag,air,support,constrain}){
 const relative=new THREE.Vector3(),wind=new THREE.Vector3(),delta=new THREE.Vector3();
 function project({a,b,len,gain,compression=1}){
  delta.subVectors(b.x,a.x);
  const length=delta.length();
  if(length<1e-9)return;
  // Sub-grid wrinkles absorb transverse compression before tensile loading.
  const scale=gain*(length-len)/length*(length<len?compression:1);
  if(!a.pin)a.x.addScaledVector(delta,scale);
  if(!b.pin)b.x.addScaledVector(delta,-scale);
 }
 for(let step=1;step<=steps;step++){
  const t=step/steps;
  support(t);
  for(const q of fixed)q.x.lerpVectors(q.start,q.end,t);
  for(const q of free){
   q.last.copy(q.x);
   q.v.y-=9.81*h;
   air(q,wind);
   relative.subVectors(q.v,wind);
   q.v.copy(wind).addScaledVector(relative,1/(1+h*(1.5+drag*relative.length())));
   q.x.addScaledVector(q.v,h);
  }
  for(let pass=0;pass<6;pass++){
   if(pass%2)for(let i=links.length-1;i>=0;i--)project(links[i]);
   else for(const link of links)project(link);
   constrain(pass);
  }
  for(const q of free)q.v.subVectors(q.x,q.last).multiplyScalar(1/h);
 }
 if(reset)for(const q of free)q.v.setScalar(0);
}
// Drive the detailed pleats, lining and trim from the same periodic material
// coordinates. Sample supports on the actual skinned cut, before displacement.
function skirtMaterial(targets,depth,columns,closed){
 const V=THREE.Vector3,M=THREE.Matrix4,rows=9,tau=2*Math.PI;
 const fixed=[],free=[],links=[],nodes=[],pieces=[],delta=new V(),tmp=new V();
 const index=(r,c)=>r*columns+(c+columns)%columns;
 const width=closed?columns:columns-1;
 let lo=Infinity,hi=-Infinity;
 for(const {source} of targets){
  const p=source.attributes.position;
  for(let i=0;i<p.count;i++){
   const angle=Math.atan2(p.getX(i),p.getZ(i));
   lo=Math.min(lo,angle);hi=Math.max(hi,angle);
  }
 }
 if(closed){lo=-Math.PI;hi=Math.PI}
 for(let r=0;r<=rows;r++)for(let c=0;c<columns;c++){
  const q={pin:!r,r,c,x:new V(),last:new V(),v:new V(),rest:new V(),
   start:new V(),end:new V(),target:new V(),shift:new V(),distance:Infinity};
  nodes.push(q);(r?free:fixed).push(q);
 }
 for(const t of targets){
  const {position:p,skinIndex,skinWeight}=t.geo.attributes;
  const table=new Map(),map=[];
  for(let i=0;i<p.count;i++){
   const u=width*(Math.atan2(p.getX(i),p.getZ(i))-lo)/Math.max(1e-8,hi-lo);
   const v=rows*Math.min(1,Math.max(0,(1.071-p.getY(i))/depth));
   const c=Math.min(width-1,Math.floor(u)),r=Math.min(rows-1,Math.floor(v));
   const a=u-c,b=v-r,offset=4*i;
   const key=skinIndex.array.slice(offset,offset+4).join()+':'+skinWeight.array.slice(offset,offset+4).join();
   if(!table.has(key))table.set(key,{offset,m:new M(),inv:new THREE.Matrix3()});
   const frame=table.get(key);
   map.push({frame,a,b,i,index:index(r,c),next:index(r,c+1)});
   const q=nodes[index(Math.round(v),Math.round(u))];
   const distance=(u-Math.round(u))**2+((1.071-p.getY(i))*rows/depth-q.r)**2;
   if(distance<q.distance){
    q.distance=distance;q.rest.fromBufferAttribute(p,i);q.frame=frame;
   }
  }
  pieces.push({t,map,table,skinIndex,skinWeight,p});
 }
 // A narrow panel may leave empty cells. Extrapolate vertically from
 // the same material column instead of joining unrelated cut edges.
 for(const q of nodes)if(!q.frame){
  let best=Infinity;
  for(const n of nodes)if(Number.isFinite(n.distance)){
   const d=Math.abs(n.r-q.r)+3*Math.abs(n.c-q.c);
   if(d>=best)continue;
   best=d;q.rest.copy(n.rest);q.rest.y+=(n.r-q.r)*depth/rows;q.frame=n.frame;
  }
 }
 function link(q,r,c,gain){
  const a=nodes[index(r,c)];
  if(a.pin&&q.pin)return;
  const len=q.rest.distanceTo(a.rest);
  if(len>1e-6)links.push({a,b:q,len,gain:gain/(a.pin||q.pin?1:2)});
 }
 for(const q of free){
  const {r,c}=q;
  link(q,r-1,c,1);
  if(r>1)link(q,r-2,c,.12);
  if(c||closed){link(q,r,c-1,.76);link(q,r-1,c-1,.22)}
  if(c<columns-1||closed)link(q,r-1,c+1,.22);
  if(c>1||closed)link(q,r,c-2,.06);
 }
 const outer=new M(),bone=new M();
 let ready=false;
 return dt=>{
  let reset=!ready||dt<0||dt>.16;
  for(const {t:{m},table,skinIndex,skinWeight} of pieces){
   outer.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);
   for(const {offset,m:frame,inv} of table.values()){
    frame.elements.fill(0);
    for(let j=offset;j<offset+4;j++){
     const w=skinWeight.array[j];if(!w)continue;
     const k=skinIndex.array[j];
     bone.multiplyMatrices(m.skeleton.bones[k].matrixWorld,m.skeleton.boneInverses[k]);
     for(let l=0;l<16;l++)frame.elements[l]+=w*bone.elements[l];
    }
    frame.premultiply(outer).multiply(m.bindMatrix);
    inv.setFromMatrix4(frame);
    if(Math.abs(inv.determinant())<1e-9)throw Error('Singular waist support');
    inv.invert();
   }
  }
  for(const q of nodes){
   q.start.copy(q.end);q.end.copy(q.rest).applyMatrix4(q.frame.m);
   if(q.start.distanceTo(q.end)>(dt===0?.00001:.35))reset=true;
  }
  if(reset)for(const q of nodes){
   q.x.copy(q.end);q.start.copy(q.end);q.v.setScalar(0);
  }
  const steps=reset?36:Math.ceil(dt*120);
  solveFabric({steps,h:reset?1/120:steps?dt/steps:0,reset,fixed,free,links,drag:5,
   air:(q,out)=>out.setScalar(0),
   support:t=>{for(const q of free)q.target.lerpVectors(q.start,q.end,t)},
   constrain(pass){
    // Tailored pleats resist motion away from the supporting underlayer.
    for(const q of free){
     const reach=.003+.042*q.r/rows;
     delta.subVectors(q.x,q.target);
     const length=delta.length();
     if(length>reach)q.x.copy(q.target).addScaledVector(delta,reach/length);
     else if(pass===5)q.x.addScaledVector(delta,-.012);
    }
   }
  });
  ready=true;
  for(const q of nodes)q.shift.subVectors(q.x,q.end);
  for(const {map,p,t} of pieces){
   for(const {i,index:k,next:l,a,b,frame} of map){
    delta.lerpVectors(nodes[k].shift,nodes[l].shift,a);
    tmp.lerpVectors(nodes[k+columns].shift,nodes[l+columns].shift,a);
    delta.lerp(tmp,b).applyMatrix3(frame.inv);
    p.setXYZ(i,p.getX(i)+delta.x,p.getY(i)+delta.y,p.getZ(i)+delta.z);
   }
   t.dirty=true;p.needsUpdate=true;
  }
 };
}

function waistPanels(){
 let visible=[],solvers=[],finish;
 return (targets,dt)=>{
  const active=targets.filter(t=>t.m.visible&&t.m.geometry===t.geo);
  if(active.length!==visible.length||active.some((t,i)=>t!==visible[i])){
   visible=active;solvers=[];finish=skirtFinish(active);
   for(const [part,length,width,closed] of [['Red skirt',.271,32,true],['Over skirt',.229,32,true],['Apron',.23,8,false]]){
    const group=active.filter(t=>t.m.userData.studyPart===part&&!/^Prayer_slip/.test(t.m.name));
    if(group.length)solvers.push(skirtMaterial(group,length,width,closed));
   }
   for(const t of active)if(/^(Pennant|Prayer_slip|Waist_sling)/.test(t.m.name)){
    const p=t.geo.attributes.position;
    let length=0;
    for(let i=0;i<p.count;i++)length=Math.max(length,1.071-p.getY(i));
    if(length>.025)solvers.push(skirtMaterial([t],length,3,false));
   }
  }
  for(const solve of solvers)solve(dt);
  return finish;
 };
}
// Project each material path after resampling. A shared hem carries the
// mean axial residual. Interior curvature absorbs the difference between
// the two walls without separating their stitched ends.
function sleevePaths(rest,faces,clear){
 const W=57,V=THREE.Vector3;
 const lengths=rest.map(face=>Array.from({length:W},(_,c)=>{
  let length=0;
  for(let i=c+W;i<face.length;i+=W)length+=face[i].distanceTo(face[i-W]);
  return length;
 }));
 const edges=faces.map(()=>Array.from({length:41},()=>new V()));
 const grad=faces.map(()=>Array.from({length:41},()=>new V()));
 const error=[0,0],norm=[0,0],tip=new V();
 return ()=>{
  for(let c=0;c<W;c++){
   const end=40*W+c;
   for(const [f,face] of faces.entries()){
    for(let i=c;i<=end;i+=W)clear(face[i],f,i,.0045);
   }
   for(const i of [c,end]){
    faces[0][i].lerp(faces[1][i],.5);
    faces[1][i].copy(faces[0][i]);
   }
   // The two faces also meet at the underarm. Relax common excess
   // about the crown before balancing their different rest lengths.
   for(let pass=0;pass<12;pass++){
    let ratio=0;
    for(let f=0;f<2;f++){
     const face=faces[f];
     let measured=0;
     for(let i=c+W;i<=end;i+=W)measured+=face[i].distanceTo(face[i-W]);
     ratio+=.5*lengths[f][c]/Math.max(1e-9,measured);
    }
    if(ratio>.998)break;
    for(let f=0;f<2;f++){
     const face=faces[f];
     for(let i=c+W;i<=end;i+=W){
      // Relax short folds before translating the hem. A direct
      // contraction through the elbow can put adjacent cells on
      // opposite sides of the same collision surface.
      if(i<end){
       tip.lerpVectors(face[Math.max(c,i-3*W)],face[Math.min(end,i+3*W)],.5);
       face[i].lerp(tip,Math.min(.48,3*(1-ratio)));
      }
      face[i].lerp(face[c],Math.min(.045,.6*(1-ratio)));
      clear(face[i],f,i,.0045);
     }
    }
    faces[0][end].lerp(faces[1][end],.5);
    faces[1][end].copy(faces[0][end]);
   }
   for(let pass=0;pass<32;pass++){
    for(let f=0;f<2;f++){
     const face=faces[f],dir=edges[f];
     let actual=0;
     for(let r=1,i=W+c;r<=40;r++,i+=W){
      const len=dir[r].subVectors(face[i],face[i-W]).length();
      actual+=len;dir[r].divideScalar(Math.max(1e-9,len));
     }
     error[f]=lengths[f][c]-actual;
     norm[f]=.5+.001;
     for(let r=1;r<40;r++){
      const g=grad[f][r].subVectors(dir[r],dir[r+1]);
      norm[f]+=g.lengthSq()*smooth26(0,5,r);
     }
    }
    if(Math.max(Math.abs(error[0]),Math.abs(error[1]))<.00015)break;
    const cross=.5*edges[0][40].dot(edges[1][40]);
    const det=norm[0]*norm[1]-cross*cross;
    const multipliers=[(norm[1]*error[0]-cross*error[1])/det,(norm[0]*error[1]-cross*error[0])/det];
    tip.setScalar(0);
    for(let f=0;f<2;f++){
     const face=faces[f],amount=Math.max(-.006,Math.min(.006,multipliers[f]));
     for(let r=1,i=W+c;r<40;r++,i+=W){
      face[i].addScaledVector(grad[f][r],amount*smooth26(0,5,r));
      clear(face[i],f,i,.0045);
     }
     tip.addScaledVector(edges[f][40],.5*amount);
    }
    faces[0][end].add(tip);clear(faces[0][end],0,end,.0045);
    faces[1][end].copy(faces[0][end]);
   }
  }
 };
}

// Restore grain length in world space after the moving thigh support.
// Keep the full relief of the cut and transfer each correction to nearby trim.
function skirtFinish(targets){
 const V=THREE.Vector3,M=THREE.Matrix4,frames=new Map(),surfaces=[],trim=[];
 const delta=new V(),temp=new V(),line=new V(),local=new V(),bone=new M();
 const vectors=n=>Array.from({length:n},()=>new V());
 for(const t of targets){
  const {m,geo,source}=t,part=m.userData.studyPart;
  const tube=/^Waist_sling/.test(m.name),ribbon=/^(Pennant|Prayer_slip)/.test(m.name);
  if(!['Red skirt','Over skirt','Apron'].includes(part)&&!tube&&!ribbon)continue;
  const {position:p,skinIndex:ids,skinWeight:w}=geo.attributes;
  const cut=source.attributes.position,refs=[];
  if(!frames.has(m.skeleton))frames.set(m.skeleton,new Map());
  const table=frames.get(m.skeleton);
  for(let i=0;i<p.count;i++){
   const k=i*4,key=ids.array.slice(k,k+4).join()+':'+w.array.slice(k,k+4).join()+':'+m.uuid;
   if(!table.has(key))table.set(key,{m,k,ids,w,f:new M(),inverse:new THREE.Matrix3()});
   refs.push(table.get(key));
  }
  const width=p.count===570?15:p.count===1458?27:ribbon?4:tube?14:0;
  const item={t,p,cut,refs,part,width,tube,ribbon};
  if(!width){trim.push(item);continue}
  const n=tube?p.count:p.count/2,move=vectors(n),world=vectors(n),length=[],gap=[];
  for(let i=0;i<n;i++){
   temp.fromBufferAttribute(cut,i);
   gap.push(tube?0:temp.distanceTo(delta.fromBufferAttribute(cut,i+n)));
   length.push(i<width?0:temp.distanceTo(delta.fromBufferAttribute(cut,i-width)));
  }
  surfaces.push({...item,n,move,world,length,gap});
 }
 // Search in the unloaded pattern, once per outfit.
 for(const item of trim){
  const choices=surfaces.filter(s=>s.part===item.part&&!s.ribbon&&!s.tube);
  item.follow=[];
  for(let i=0;i<item.p.count;i++){
   temp.fromBufferAttribute(item.cut,i);
   let min=Infinity,best;
   for(const s of choices)for(let k=0;k<s.n;k++){
    const d=temp.distanceToSquared(delta.fromBufferAttribute(s.cut,k));
    if(d<min){min=d;best=s.move[k]}
   }
   item.follow.push(best);
  }
 }
 function shift(p,i,ref,displacement){
  local.copy(displacement).applyMatrix3(ref.inverse);
  p.setXYZ(i,p.getX(i)+local.x,p.getY(i)+local.y,p.getZ(i)+local.z);
 }
 return ()=>{
  for(const [sk,table] of frames)for(const {m,k,ids,w,f,inverse} of table.values()){
   f.elements.fill(0);
   for(let j=k;j<k+4;j++){
    const weight=w.array[j];if(!weight)continue;
    const id=ids.array[j];
    bone.multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]);
    for(let a=0;a<16;a++)f.elements[a]+=weight*bone.elements[a];
   }
   f.multiply(m.bindMatrix).premultiply(m.bindMatrixInverse).premultiply(m.matrixWorld);
   inverse.setFromMatrix4(f);
   if(Math.abs(inverse.determinant())<1e-9)throw Error('Invalid material frame');
   inverse.invert();
  }
  for(const {t,n,width,p,refs,world,move,length,gap,tube} of surfaces){
   for(let i=0;i<n;i++){
    const pt=world[i].fromBufferAttribute(p,i).applyMatrix4(refs[i].f);
    const inner=tube?pt:temp.fromBufferAttribute(p,i+n).applyMatrix4(refs[i+n].f);
    delta.subVectors(inner,pt).setLength(gap[i]);
    if(i>=width){
     const prev=world[i-width];
     line.subVectors(pt,prev).setLength(length[i]);
     move[i].addVectors(prev,line).sub(pt);
     pt.add(move[i]);
    }
    shift(p,i,refs[i],move[i]);
    if(tube)continue;
    delta.add(pt).sub(inner);
    shift(p,i+n,refs[i+n],delta);
   }
   t.dirty=true;p.needsUpdate=true;normals94(t.geo);
  }
  for(const {t,p,refs,follow} of trim){
   for(let i=0;i<p.count;i++)if(follow[i])shift(p,i,refs[i],follow[i]);
   t.dirty=true;p.needsUpdate=true;normals94(t.geo);
  }
 };
}
