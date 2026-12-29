 // Slide a compressed section along its support. Both walls share each
 // row displacement, so the cross-cut paths and gauge stay invariant.
 function spread321(panels){
  // Freeze the original boundaries before any panel is moved.
  const ring=panels.filter(s=>s.next);
  for(const s of ring){
   const {world:x,width:w,n}=s;
   const mid=w>>1;
   s.edge321=Math.abs(x[n-1].distanceTo(s.next.world[n-w])-s.pattern[n-1].distanceTo(s.next.pattern[n-w]));
   s.pull321=x[n-w+mid].clone().sub(x[mid]).normalize();
   if(s.route319)s.pull321.addScaledVector(s.route319.axis,.65);
   s.pull321.y-=1.3;
   s.pull321.normalize();
  }
  for(const s of ring)slide321(s);
 }
 function slide321(s){
  if(!s.next||!s.route319)return;
  const {world:x,lining:y,n,width:w,route319:{axis,gain}}=s;
  const rows=n/w,mid=w>>1,last=n-w,hem=x[last+mid],pin=x[mid];
  let length=0;
  for(let i=w+mid;i<n;i+=w)length+=x[i].distanceTo(x[i-w]);
  const chord=hem.distanceTo(pin);
  const load=gain*(1-THREE.MathUtils.smoothstep(chord/length,.32,.82));
  if(load<.01||thigh.intersects(s))return;
  const ref=state318(s);
  const offset=Array.from({length:rows},()=>new V());
  const along=hem.clone().sub(pin).normalize();
  const drive=along.clone().multiplyScalar(.65).addScaledVector(axis,.42);
  drive.y-=.9;
  drive.normalize();
  const shared=s.pull321.clone().multiplyScalar(2).add(s.prev.pull321).add(s.next.pull321).normalize();
  const tangent=new V(),step=new V();
  // Bend each path toward the unloading direction without demanding
  // extra length. Project the common shift against both walls below.
  function proposal(surface){
   for(let r=1;r<rows;r++){
    const i=r*w+mid;
    tangent.subVectors(ref.x[i],ref.x[i-w]);
    const pitch=tangent.length();
    tangent.normalize();
    step.copy(surface?shared:drive);
    if(surface){
     const near=thigh.nearest303(ref.x[i],.035);
     if(near){
      const normal=near.normal;
      step.addScaledVector(normal,-Math.min(0,step.dot(normal)));
      step.addScaledVector(normal,.24*THREE.MathUtils.smoothstep(near.depth,-.035,0));
     }
    }
    step.addScaledVector(tangent,-step.dot(tangent));
    offset[r].copy(offset[r-1]).addScaledVector(step,.095*load*pitch);
   }
  }
  const paths=[];
  for(const wall of [ref.x,ref.y])for(let c=0;c<w;c++){
   const rest=[];
   for(let i=w+c;i<n;i+=w)rest.push(wall[i].distanceTo(wall[i-w]));
   paths.push({wall,c,rest});
  }
  // Solve the linearized material paths together. Orthogonalizing the
  // rows prevents neighbouring yarns from undoing each other's update.
  function project(){
   const dim=3*(rows-1),basis=paths.map(()=>new Float64Array(dim));
   const correction=new Float64Array(dim);
   for(let it=0;it<6;it++){
    correction.fill(0);
    let rank=0,peak=0;
    for(const {wall,c,rest} of paths){
     const g=basis[rank];
     g.fill(0);
     let residual=0;
     for(let r=1;r<rows;r++){
      const i=r*w+c,j=3*(r-1);
      tangent.subVectors(wall[i],wall[i-w]).add(offset[r]).sub(offset[r-1]);
      residual+=rest[r-1]-tangent.length();
      tangent.normalize();
      g[j]=tangent.x;g[j+1]=tangent.y;g[j+2]=tangent.z;
      if(r>1){g[j-3]-=tangent.x;g[j-2]-=tangent.y;g[j-1]-=tangent.z;}
     }
     peak=Math.max(peak,Math.abs(residual));
     for(let j=0;j<dim;j++)residual-=g[j]*correction[j];
     for(let k=0;k<rank;k++){
      const v=basis[k];
      let dot=0;
      for(let j=0;j<dim;j++)dot+=v[j]*g[j];
      for(let j=0;j<dim;j++)g[j]-=dot*v[j];
     }
     let den=0;
     for(let j=0;j<dim;j++)den+=g[j]*g[j];
     if(den<1e-8)continue;
     const inv=1/Math.sqrt(den);
     const step=THREE.MathUtils.clamp(residual*inv,-.001,.001);
     for(let j=0;j<dim;j++){g[j]*=inv;correction[j]+=g[j]*step;}
     rank++;
    }
    if(peak<.000005)break;
    for(let r=1;r<rows;r++)offset[r].add(tangent.fromArray(correction,3*(r-1)));
   }
  }
  function apply(scale){
   for(let i=w;i<n;i++){
    const delta=offset[Math.floor(i/w)];
    x[i].copy(ref.x[i]).addScaledVector(delta,scale);
    y[i].copy(ref.y[i]).addScaledVector(delta,scale);
   }
  }
  // Prefer coherent sliding, then shorten the turn where material
  // paths or the clearance test block the larger displacement.
  const neighbors=[[last,s.prev,n-1],[n-1,s.next,last]].map(([i,t,j])=>{
   const peer=t.world[j],rest=s.pattern[i].distanceTo(t.pattern[j]);
   const prior=i===last?s.prev.edge321:s.edge321;
   return {i,peer,rest,limit:Math.min(prior+.0018,Math.max(prior,.0034))};
  });
  proposal(false);
  const direct=offset.map(v=>v.clone());
  proposal(true);
  const supported=offset.map(v=>v.clone());
  // Distribute the remaining bend throughout the free arc. Seek an
  // admissible low-energy configuration before accepting a partial step.
  const smooth=offset.map((_,r)=>shared.clone().multiplyScalar(.013*load*r/(rows-1)));
  let best=0,solution=null;
  for(const scale of [1.45,1,.72,.52,.35,.2,.1,.05])for(const target of [smooth,supported,direct]){

   for(let r=1;r<rows;r++)offset[r].copy(target[r]).multiplyScalar(scale);
   project();

   apply(1);
   if(hem.distanceTo(pin)<=chord||hem.y>ref.x[last+mid].y+.0002)continue;
   if(neighbors.some(({i,peer,rest,limit})=>Math.abs(x[i].distanceTo(peer)-rest)>limit))continue;
   if(paths.some(({wall,c,rest})=>{
    const points=wall===ref.x?x:y;
    let err=0;
    for(let r=1;r<rows;r++){
     const i=r*w+c;
     const delta=points[i].distanceTo(points[i-w])-rest[r-1];
     if(Math.abs(delta)>.0012)return true;
     err+=delta;
    }
    return Math.abs(err)>.000035;
   }))continue;
   const trial=state318(s);
   if(trial.hits||trial.flip>ref.flip||trial.opposed>ref.opposed||trial.warp>ref.warp+.00005)continue;
   const drop=ref.x[last+mid].y-hem.y;
   const score=drop+hem.distanceTo(pin)-chord;
   if(score>best){
    best=score;
    solution=offset.map(v=>v.clone());
   }
   if(best>.012)break;
  }
  if(solution)for(let r=1;r<rows;r++)offset[r].copy(solution[r]);
  apply(solution?1:0);
 }
