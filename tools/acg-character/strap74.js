 // Fit the inner face in posed chest space. Keep the authored attachment
 // points and the unloaded geometry, including across pack remounts.
 {
  const rain=role==='amemori_sumiha',navy=role==='yeh_chengxi',S=smooth26;
  const frame=new T.Matrix4(),bone=new T.Matrix4(),skin=new T.Matrix4();
  const bands=[],cloth=[],trim=[];
  for(const m of meshes){
   if(!m.isSkinnedMesh)continue;
   const n=name(m).split('.')[0],src=m.geometry,p=src.attributes.position;
   if(/^(Kosode|Lapel|Shoulder|Shoulder facing|Blouse|Underlayer|Windbreaker|Jersey|Balloon sleeve|Puffed cotton)$/.test(n)){
    const ids=src.index.array,faces=[],used=new Set();
    for(let i=0;i<ids.length;i+=3){
     const f=[ids[i],ids[i+1],ids[i+2]];
     if(f.every(k=>p.getY(k)<.99||Math.abs(p.getX(k))>.265))continue;
     faces.push(f);for(const k of f)used.add(k);
    }
    cloth.push({m,p,faces,used,pts:Array.from({length:p.count},()=>new V())});
   }
   if(navy&&m.userData.wardrobeSlot==='pack'&&/^(Buckle\.0(05|06|07|08|14|15|16|17)|Keeper\.00[37]|Lock\.04[23]|Prong\.00[13]|Strap end(\.001)?)$/.test(name(m))){
    const g=src.clone();m.geometry=g;
    cleanup.push(()=>{if(m.geometry===g)m.geometry=src;g.dispose()});
    trim.push({g,p,n,center:new T.Box3().setFromBufferAttribute(p).getCenter(new V())});
   }
   if(rain&&m.userData.wardrobeSlot==='pack'&&['Piping','Pin','Slider','Webbing rivet','Sternum belt'].includes(n)){
    const g=src.clone();m.geometry=g;
    cleanup.push(()=>{if(m.geometry===g)m.geometry=src;g.dispose()});
    trim.push({g,p,n,center:new T.Box3().setFromBufferAttribute(p).getCenter(new V())});
   }
   if(m.userData.wardrobeSlot!=='pack'||!['Shoulder harness','Shoulder strap','Strap pad','Strap leather','Shoulder pad'].includes(n))continue;
   const pad=n.endsWith('pad')||n==='Strap leather',w=rain?(pad?9:7):navy?20:12;
   const count=p.count/(rain?2*w:w);
   if(count!==(rain?(pad?25:61):navy?(pad?10:22):37))throw Error('Unexpected webbing topology '+n);
   const g=src.clone();m.geometry=g;
   cleanup.push(()=>{if(m.geometry===g)m.geometry=src;g.dispose()});
   const rows=Array.from({length:count},(_,j)=>Array.from({length:rain?w*2:w},(_,k)=>({
    i:j*w+k%w+(rain&&k>=w?count*w:0),v:new V()
   })));
   bands.push({m,p,g,rows,pad,leather:n==='Strap leather'});
  }
  const ray=new T.Ray(),hit=new V(),tmp=new V(),up=new V();
  const tris=[],bins=new Map();
  function distance(v,n){
   let d=.084;
   ray.origin.copy(v).addScaledVector(n,.046);ray.direction.copy(n).negate();
   const {x,y,z}=v;
   for(const f of bins.get(Math.floor(x*20)+100*Math.floor(y*20))||[]){
    if(x<f.x0||x>f.x1||y<f.y0||y>f.y1||z<f.z0||z>f.z1)continue;
    if(ray.intersectTriangle(f.a,f.b,f.c,false,hit))d=Math.min(d,ray.origin.distanceTo(hit));
   }
   return d===.084?null:.046-d;
  }
  function write(m,p,i,v){
   const {skinIndex:si,skinWeight:sw}=m.geometry.attributes;
   skin.elements.fill(0);
   for(let j=4*i;j<4*i+4;j++){
    const k=si.array[j],w=sw.array[j];if(!w)continue;
    bone.multiplyMatrices(m.skeleton.bones[k].matrixWorld,m.skeleton.boneInverses[k]);
    for(let h=0;h<16;h++)skin.elements[h]+=w*bone.elements[h];
   }
   skin.multiply(m.bindMatrix).premultiply(m.bindMatrixInverse).premultiply(m.matrixWorld).premultiply(frame);
   if(Math.abs(skin.determinant())<1e-7)return;
   v.applyMatrix4(skin.invert());p.setXYZ(i,v.x,v.y,v.z);
  }
  updates.push(()=>{
   if(!bands.some(o=>o.m.visible))return;
   const sk=bands[0].m.skeleton,id=sk.bones.findIndex(b=>b.name==='UpperChest');
   frame.multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]).invert();
   let index=0;for(const bin of bins.values())bin.length=0;
   for(const {m,p,faces,used,pts} of cloth){
    if(!m.visible||!m.parent.visible)continue;
    for(const k of used)m.boneTransform(k,pts[k].fromBufferAttribute(p,k)).applyMatrix4(m.matrixWorld).applyMatrix4(frame);
    for(const [i,j,k] of faces){
     const a=pts[i],b=pts[j],c=pts[k];
     if(Math.abs(a.x)<.009||Math.abs(a.x)>.257)continue;
     const f=tris[index++]??={};
     f.a=a;f.b=b;f.c=c;
     f.x0=Math.min(a.x,b.x,c.x)-.046;f.x1=Math.max(a.x,b.x,c.x)+.046;
     f.y0=Math.min(a.y,b.y,c.y)-.046;f.y1=Math.max(a.y,b.y,c.y)+.046;
     f.z0=Math.min(a.z,b.z,c.z)-.046;f.z1=Math.max(a.z,b.z,c.z)+.046;
     for(let x=Math.floor(f.x0*20);x<=f.x1*20;x++)for(let y=Math.floor(f.y0*20);y<=f.y1*20;y++){
      const key=x+100*y;
      if(!bins.has(key))bins.set(key,[]);
      bins.get(key).push(f);
     }
    }
   }
   tris.length=index;
   for(const {m,p,g,rows,pad,leather} of bands){
    if(!m.visible)continue;
    const dst=g.attributes.position;dst.copyArray(p.array);
    const profile=rows.map((ring,j)=>{
     const c=new V();
     for(const {v,i} of ring)c.add(m.boneTransform(i,v.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).applyMatrix4(frame));
     c.divideScalar(ring.length);
     // Route the return between the torso and the sleeve.
     if(!rain&&!pad){
      const inset=navy?.032*S(10,14,j)*(1-S(16,20,j)):.012*S(20,25,j)*(1-S(26,31,j));
      const dx=-Math.sign(c.x)*inset;
      c.x+=dx;for(const a of ring)a.v.x+=dx;
     }
     // A flat strip turns around the ribs instead of stretching its outside edge.
     if(rain&&!pad){
      const wrap=S(0,5,j)*(1-S(18,26,j));
      const dx=-Math.sign(c.x)*wrap*(.006+.014*(1-S(6,11,j)));
      c.x+=dx;
      for(const {v} of ring)v.x+=dx;
     }
     const w=rain?1:S(1.15,1.29,c.y);
     const n=new V((1-w)*c.x,w*Math.max(0,c.y-1.25),c.z).normalize();
     const blend=pad?1:rain?S(0,3,j)*(1-S(41,46,j)):navy?S(0,2,j)*(1-S(16,21,j)):S(1,4,j)*(1-S(32,36,j));
     return {c,n,blend,ring};
    });
    for(const [j,row] of profile.entries()){
     if(!row.blend)continue;
     const {c,n,ring}=row;
     const t=tmp.subVectors(profile[Math.min(j+1,rows.length-1)].c,profile[Math.max(0,j-1)].c).normalize();
     const u=new V().crossVectors(t,n).normalize();
     if(u.x<0)u.negate();
     let half=0;
     for(const a of ring){
      up.subVectors(a.v,c);
      a.x=up.dot(u);a.h=up.dot(n);
      half=Math.max(half,Math.abs(a.x));
     }
     // Sample both selvedges and the interior. Resist crosswise creases.
     const turn=rain&&!pad?S(0,5,j)*(1-S(18,27,j)):0;
     const ratio=1-.24*turn;
     const h=[];
     if(rain||(!pad&&j>(navy?12:19)))for(let k=-2;k<=2;k++)h.push(distance(tmp.copy(c).addScaledVector(u,half*ratio*k/2),n));
     const valid=h.filter(x=>x!==null);
     const mid=valid.length?valid.reduce((a,b)=>a+b,0)/valid.length:0;
     const limit=.012+.004*turn;
     const slope=Math.max(-limit,Math.min(limit,h.reduce((s,x,k)=>s+(k-2)*((x??mid)-mid),0)/5));
     const base=Math.max(mid,...h.map((x,k)=>x===null?-.05:x-slope*(k-2)/2-.0003));
     if(turn)for(const a of ring)a.v.addScaledVector(u,(ratio-1)*a.x);
     row.half=half;row.slope=slope;
     row.offset=base+(leather?.013:pad?.009:rain?.0056+.002*S(11,15,j)*(1-S(20,24,j)):.001);
     const tilt=ring.reduce((s,a)=>s+a.x*a.h,0)/ring.reduce((s,a)=>s+a.x*a.x,0);
     row.depth=0;
     for(const a of ring){
      a.layer=a.h-tilt*a.x;
      row.depth=Math.max(row.depth,Math.abs(a.layer));
     }
    }
    for(let pass=0;pass<4;pass++){
     for(const [j,r] of profile.entries()){
      if(!r.blend)continue;
      const a=profile[j-1],b=profile[j+1];
      if(!a?.blend||!b?.blend)continue;
      r.next=Math.max(r.offset-.00015,.5*r.offset+.25*(a.offset+b.offset));
      r.tilt=.5*r.slope+.25*(a.slope+b.slope);
     }
     for(const r of profile)if(r.next!==undefined){r.offset=r.next;r.slope=r.tilt}
    }
    for(const [j,station] of profile.entries()){
     const {ring,blend,n,offset,half,depth,slope}=station;
     if(!blend)continue;
     const follow=rain?1:pad?0:S(navy?12:19,navy?14:23,j);
     for(const {i,v,x,h,layer} of ring){

      const contact=offset+slope*x/half-h+layer*(leather?.001:pad?.0018:.002)/Math.max(.001,depth);
      const lift=pad?0:(navy?.0006:.0001)-.26*layer;
      const delta=lift+follow*(contact-lift);
      write(m,dst,i,v.addScaledVector(n,delta*blend));
     }
    }
    if(navy&&!pad)for(const item of trim){
     if(item.center.x*p.getX(0)<0)continue;
     const src=item.p,out=item.g.attributes.position;
     // Use both faces of the buckle station so the frame translates as a unit.
     const k=14*20;
     const shift=new V();
     for(let i=k;i<k+20;i++)shift.add(tmp.fromBufferAttribute(dst,i).sub(up.fromBufferAttribute(p,i)));
     shift.multiplyScalar(.05);
     for(let i=0;i<src.count;i++){
      const t=item.n==='Strap end'?S(1.11,1.19,src.getY(i)):1;
      tmp.fromBufferAttribute(src,i).addScaledVector(shift,t);
      out.setXYZ(i,tmp.x,tmp.y,tmp.z);
     }
     out.needsUpdate=true;
     if(item.n==='Strap end')item.g.computeVertexNormals();
     item.g.computeBoundingSphere();
    }
    if(rain&&!pad)for(const item of trim){
     const src=item.p,edge=item.g.attributes.position;
     const sign=Math.sign(p.getX(0));
     if(item.n!=='Piping'){
      const belt=item.n==='Sternum belt';
      if(!belt&&item.center.x*sign<0)continue;
      // Keep the buckle rigid. Blend only the soft ends of the chest belt.
      const y=belt?1.29:item.center.y;
      let j=0;while(j<22&&p.getY(j*7+3)<y)j++;
      const k=j*7+3;
      const z=a=>(a.getZ(k)+a.getZ(k+427))*.5;
      const dx=dst.getX(k)-p.getX(k);
      const dz=Math.max(-.018,Math.min(.018,z(dst)-z(p)));
      for(let i=0;i<src.count;i++){
       const x=src.getX(i);
       if(belt&&x*sign<0)continue;
       const amount=belt?S(.056,.095,Math.abs(x)):1;
       edge.setXYZ(i,x+dx*amount,src.getY(i),src.getZ(i)+dz*amount);
      }
      edge.needsUpdate=true;if(belt)item.g.computeVertexNormals();
      continue;
     }
     if(src.getX(0)*sign<0)continue;
     // Bind piping to a continuous station along its own outer seam.
     const side=Math.abs(src.getX(0)-p.getX(0))<Math.abs(src.getX(0)-p.getX(6))?0:6;
     if(!item.bind){
      item.bind=[];
      for(let i=0;i<src.count;i++){
       const v=new V().fromBufferAttribute(src,i);let best=Infinity,anchor;
       for(let j=0;j<60;j++){
        const k=7*j+side,a=new V().fromBufferAttribute(p,k),b=new V().fromBufferAttribute(p,k+7);
        const line=new T.Line3(a,b),t=line.closestPointToPointParameter(v,true),d=line.at(t,tmp).distanceToSquared(v);
        if(d<best){best=d;anchor={k,t}}
       }
       item.bind.push(anchor);
      }
     }
     for(const [i,{k,t}] of item.bind.entries()){
      const at=q=>tmp.fromBufferAttribute(q,k).lerp(up.fromBufferAttribute(q,k+7),t);
      const v=new V().fromBufferAttribute(src,i).sub(at(p)).add(at(dst));
      edge.setXYZ(i,v.x,v.y,v.z);
     }
     edge.needsUpdate=true;item.g.computeVertexNormals();
    }
    dst.needsUpdate=true;g.computeVertexNormals();g.computeBoundingSphere();
   }
   if(!rain)view.fit35.press();
  });
 }
