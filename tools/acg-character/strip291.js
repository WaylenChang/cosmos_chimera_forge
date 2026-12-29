 // Linearize distance constraints on the tangent plane of each warp.
 // Neighbouring links share a single particle, giving a tridiagonal
 // Gram matrix. Move the cut in closed rings between iterations.
 function strip291(group,closed,passes){
  const count=group.reduce((s,t)=>s+t.width,0),n=count-1;
  const pos=[],prev=[],len=[],pitch=[],axis=[],left=[],right=[],shift=[];
  const inv=new Float64Array(n),lambda=new Float64Array(n),off=new Float64Array(n);
  const d=new V();
  for(let i=0;i<count;i++){
   axis.push(new V());left.push(new V());right.push(new V());shift.push(new V());
  }
  for(let row=1;row<group[0].n/group[0].width;row++){
   let z=0;
   for(const s of group)for(let c=0;c<s.width;c++,z++){
    const i=row*s.width+c;
    pos[z]=s.world[i];prev[z]=s.world[i-s.width];pitch[z]=s.length[i];
    len[z]=c?s.restWidth[i]:closed?s.prev.join[i+s.width-1]:0;
   }
   for(let pass=0;pass<passes;pass++){
    const start=closed?pass*37%count:0;
    let peak=0;
    for(let i=0;i<count;i++)axis[i].subVectors(pos[i],prev[i]).normalize();
    for(let r=0;r<n;r++){
     const i=(start+r)%count,j=(i+1)%count;
     const l=d.subVectors(pos[j],pos[i]).length();
     d.multiplyScalar(1/(l+1e-12));
     const a=left[r].copy(d).negate().addScaledVector(axis[i],axis[i].dot(d));
     const b=right[r].copy(d).addScaledVector(axis[j],-axis[j].dot(d));
     const error=len[j]-l;
     peak=Math.max(peak,Math.abs(error));
     const diagonal=a.lengthSq()+b.lengthSq()+(error>0?.10:.001);
     off[r]=r?a.dot(right[r-1]):0;
     inv[r]=1/(diagonal-(r?off[r]*off[r]*inv[r-1]:0));
     lambda[r]=(error-(r?off[r]*lambda[r-1]:0))*inv[r];
    }
    if(peak<.00001)break;
    for(const x of shift)x.setScalar(0);
    for(let r=n-1;r>=0;r--){
     const i=(start+r)%count,j=(i+1)%count;
     if(r<n-1)lambda[r]-=off[r+1]*inv[r]*lambda[r+1];
     shift[i].addScaledVector(left[r],lambda[r]);
     shift[j].addScaledVector(right[r],lambda[r]);
    }
    for(let i=0;i<count;i++){
     const s=shift[i].multiplyScalar(.76);
     if(s.lengthSq()>.09*pitch[i]*pitch[i])s.setLength(.3*pitch[i]);
     pos[i].sub(prev[i]).add(s).setLength(pitch[i]).add(prev[i]);
    }
   }
  }
 }
 function precondition291(pieces,passes){
  const seen=new Set();
  for(const s of pieces){
   if(s.tube||seen.has(s))continue;
   const group=[];
   for(let a=s;a&&!seen.has(a);a=a.next){
    group.push(a);seen.add(a);
    a.restWidth??=a.pattern.map((v,i)=>i%a.width?v.distanceTo(a.pattern[i-1]):0);
    a.join??=a.pattern.map((v,i)=>a.next&&i%a.width===a.width-1?v.distanceTo(a.next.pattern[i+1-a.width]):0);
    a.offset??=a.pattern.map(()=>new V());
   }
   strip291(group,!!s.next,passes);
  }
 }
