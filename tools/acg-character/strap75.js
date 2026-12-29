  // Use private surfaces for pressure. The other two roles already have
  // private clothing restored by resetSeat at the start of the frame.
  if(rain)for(const o of cloth){
   const src=o.m.geometry,g=src.clone();
   o.m.geometry=g;o.rest=src;o.p=g.attributes.position;
   cleanup.push(()=>{if(o.m.geometry===g)o.m.geometry=src;g.dispose()});
  }
  const fitted=[],contactRows=[],previous75=new Map();
  updates.push(dt=>{
   for(const o of cloth)if(o.pressed&&o.rest){
    for(const attr of ['position','normal']){
     const a=o.m.geometry.attributes[attr];a.copyArray(o.rest.attributes[attr].array);a.needsUpdate=true;
    }
    o.pressed=false;
   }
   fitted.length=contactRows.length=0;
   if(!bands.some(o=>o.m.visible)){previous75.clear();return}
   if(!(dt>=0&&dt<.1))previous75.clear();
// ---
    // Retain the fitted pitch across the strip. Relax abrupt turns on each
    // material rail and damp only the change relative to the moving chest.
    if(!pad)for(const [j,r] of profile.entries()){
     const route=rain?0:navy?S(12,15,j)*(1-S(16,19,j)):S(21,25,j)*(1-S(27,31,j));
     const crown=role==='roen'?S(4,6.5,j)*(1-S(11,13.5,j)):0;
     for(const a of r.ring){
      a.v.z+=route*(navy?.014:.011);
      if(navy)a.v.addScaledVector(r.n,.0027*S(1,3,j)*(1-S(8,13,j)));
      if(role==='roen')a.v.addScaledVector(r.n,.0035*S(0,1,j)*(1-S(2,4,j)));
      const under=navy?S(10,13,j)*(1-S(15,17,j)):S(18,22,j)*(1-S(28,31,j));
      if(!rain)a.v.x-=Math.sign(a.v.x)*(navy?.013:.014)*under;
      a.v.x-=Math.sign(a.v.x)*(route*.004+(role==='roen'?.011*S(0,2,j)*(1-S(4,7,j)):0));
      if(crown){
       // Spread load across the armhole instead of dipping into the opening.
       const ridge=1.424-.55*(Math.abs(a.v.x)-.118)**2;
       const lift=ridge+.7*a.layer-a.v.y;
       a.v.y+=crown*(.5*(lift+Math.hypot(lift,.0015))-.25*Math.max(0,-lift));
      }
      if(rain)a.v.addScaledVector(r.n,.005*S(35,38,j)*(1-S(39,42,j))+.0015*S(6,9,j)*(1-S(11,15,j)));
     }
    }
    if(rain&&pad)for(const [j,r] of profile.entries())for(const a of r.ring)a.v.addScaledVector(r.n,.003*(1-S(0,4,j))+.003*S(19,24,j));
    const last=previous75.get(m);
    const memory=last?Math.exp(-dt/.033):0;
    const pose=new Float32Array(dst.count*3);
    for(const row of profile)for(const a of row.ring)a.guide=a.v.clone();
    for(const [j,r] of profile.entries()){
     const amount=r.blend*(pad?.13:rain?.19:.22);
     for(const [k,a] of r.ring.entries()){
      const v=a.v;
      if(amount&&j>0&&j+1<profile.length){
       tmp.addVectors(profile[j-1].ring[k].guide,profile[j+1].ring[k].guide).multiplyScalar(.5).sub(v).clampLength(0,.018);
       v.addScaledVector(tmp,amount);
      }
      if(memory&&amount){
       tmp.fromArray(last,3*a.i).sub(v);
       // A loaded strap follows fast torso motion immediately. Only
       // the remaining small elastic lag survives the support solve.
       const lag=dt===0?1:Math.min(memory,.0012/Math.max(.0001,tmp.length()));
       v.addScaledVector(tmp,lag);
      }
      v.toArray(pose,3*a.i);
      if(amount)write(m,dst,a.i,tmp.copy(v));
     }
    }
    previous75.set(m,pose);
    fitted.push({m,g,profile,pad,leather});
    if(!pad){
     for(const r of profile){
      r.c.set(0,0,0);
      for(const a of r.ring)r.c.add(a.v);
      r.c.divideScalar(r.ring.length);
     }
     for(let j=1;j<profile.length;j++){
      const a=profile[j-1],b=profile[j];
      if(!a.blend||!b.blend)continue;
      const center=a.c.clone().lerp(b.c,.5),t=b.c.clone().sub(a.c),len=t.length();
      if(len<.001)continue;
      t.divideScalar(len);
      const n=a.n.clone().add(b.n);
      n.addScaledVector(t,-n.dot(t)).normalize();
      const u=new V().crossVectors(t,n).normalize();
      let width=0;
      const section=[];
      for(const r of [a,b])for(const v of r.ring){
       tmp.subVectors(v.v,r.c);
       const x=tmp.dot(u);
       width=Math.max(width,Math.abs(x));section.push(x,tmp.dot(n));
      }
      contactRows.push({center,t,n,u,len,width,section});
     }
    }
// ---
   // Resolve the inner face and side contact separately. Cache the nearby
   // segments for each cell rather than testing every strip per vertex.
   const grid=new Map(),delta=new V(),q=new V();
   for(const o of cloth){
    const {m,p,used}=o;
    if(!m.visible||!m.parent.visible)continue;
    const sleeve=/^(Balloon sleeve|Puffed cotton)/.test(name(m));
    let pressed=false;
    for(const i of used){
     m.boneTransform(i,q.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).applyMatrix4(frame);
     if(Math.abs(q.x)<.025||Math.abs(q.x)>.26)continue;
     const x=Math.floor(q.x*20),y=Math.floor(q.y*20),z=Math.floor(q.z*20),key=x+y*100+z*10000;
     let near=grid.get(key);
     if(!near){
      tmp.set((x+.5)/20,(y+.5)/20,(z+.5)/20);
      near=contactRows.filter(r=>r.center.distanceToSquared(tmp)<.015);grid.set(key,near);
     }
     let best=0;
     for(const {center,t,n,u,len,width,section} of near){
      tmp.subVectors(q,center);
      const s=tmp.dot(t),across=tmp.dot(u),h=tmp.dot(n);
      const end=Math.abs(s)-len*.5,edge=Math.abs(across)-width;
      if(end>.013||edge>.014||h<-.025||h>.035)continue;
      const mask=(1-S(.001,.013,end))*(1-S(.001,.014,edge));
      if(sleeve&&center.y>=1.27){
       const d=Math.sign(center.x);
       const overlap=Math.abs(center.x)+Math.abs(u.x)*width+.007-d*q.x;
       const push=mask*Math.min(.025,Math.max(0,overlap))*(1-S(.015,.037,Math.abs(h)))*(1-S(.034,.06,overlap));
       if(push>best){best=push;delta.set(d*push,0,0)}
       continue;
      }
      if(sleeve){
       // The sleeve passes behind the return. Keep its inner fold out
       // of the rear edge without displacing the whole upper arm.
       const side=Math.sign(center.x);
       const lateral=side*(center.x-q.x)+Math.abs(u.x)*width+.006;
       const relief=mask*Math.max(0,Math.min(.023,lateral))*(1-S(.016,.035,Math.abs(h)))*(1-S(.032,.055,lateral));
       if(relief>best){best=relief;delta.set(side*relief,0,0)}
       const depth=q.z-(center.z+Math.max(-.5*len,Math.min(.5*len,s))*t.z-Math.abs(u.z)*width-.005);
       const push=Math.min(.021,depth)*mask*(1-S(.017,.036,Math.abs(h)))*(1-S(.023,.046,depth));
       if(push>best&&lateral>.019){delta.set(0,0,-push);best=push}
       continue;
      }

      const f=Math.max(0,Math.min(1,.5+s/len)),stride=section.length/2;
      let floor=.05;
      for(let k=0;k<stride;k+=2){
       const x=section[k]*(1-f)+section[k+stride]*f;
       const y=section[k+1]*(1-f)+section[k+stride+1]*f;
       floor=Math.min(floor,y+.22*Math.abs(across-x));
      }
      const depth=h-floor+(navy?.003:rain?.0018:.0024);
      const push=Math.min(.012,depth)*mask*(1-S(.015,.032,depth));
      if(push>best){best=push;delta.copy(n).multiplyScalar(-push)}
     }
     if(role==='roen'&&/^(Windbreaker|Jersey)/.test(name(m))&&q.y>1.389){
      // The jacket bridges the arm opening with long triangles. Compress
      // the whole bridge, tapering outside its seams, including both ends.
      const w=S(.036,.077,Math.abs(q.x))*(1-S(.161,.195,Math.abs(q.x)))*(1-S(.075,.103,Math.abs(q.z)));
      const arch=1.420-.22*q.z*q.z-6.5*Math.max(0,Math.abs(q.z)-.037)**2;
      const compression=w*Math.min(.017,Math.max(0,q.y-arch));
      if(compression>best){best=compression;delta.set(0,-best,0)}
     }
     if(best>0){write(m,p,i,q.add(delta));pressed=true}
    }
    if(pressed){
     p.needsUpdate=true;m.geometry.computeVertexNormals();o.pressed=true;
    }
   }
   // Seat the two edges independently against the deformed surface.
   // The narrow phase uses metric distance, including triangle interiors.
   for(const {m,p,used,pts} of cloth)if(m.visible&&m.parent.visible)
    for(const i of used)m.boneTransform(i,pts[i].fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).applyMatrix4(frame);
   const triangle=new T.Triangle(),closest=new V();
   function gap(v){
    let d=.011;
    for(const f of bins.get(Math.floor(v.x*20)+100*Math.floor(v.y*20))||[]){
     if(v.x<f.x0+.016||v.x>f.x1-.016||v.y<f.y0+.016||v.y>f.y1-.016||v.z<f.z0+.016||v.z>f.z1-.016)continue;
     triangle.set(f.a,f.b,f.c).closestPointToPoint(v,closest);
     d=Math.min(d,v.distanceTo(closest));
    }
    return d;
   }
   for(const {m,g,profile,pad} of fitted){
    if(pad)continue;
    const p=g.attributes.position;
    for(const r of profile){
     r.seat=[0,0];
     if(!r.blend)continue;
     const left=rain?[0,7]:navy?[0,2,18]:[2,4];
     const right=rain?[6,13]:navy?[8,10,12]:[8,10];
     const center=rain?[3,10]:navy?[5,15]:[0,6];
     const space=indices=>Math.min(...indices.map(i=>gap(r.ring[i].v)));
     const middle=space(center);
     const cap=rain?.002:navy?.0008:.001;
     const distances=[space(left),space(right)];
     const interior=Math.min(middle,...distances);
     r.side=Math.sign(r.ring[left[0]].x);
     r.seat=distances.map(d=>Math.min(cap,.52*Math.max(0,Math.min(d,middle+.001,interior+.0006)-.0024)));
    }
    for(const [j,r] of profile.entries()){
     if(!r.blend)continue;
     const edges=r.seat.map((x,i)=>Math.min(x,.5*x+.25*((profile[j-1]?.seat[i]||0)+(profile[j+1]?.seat[i]||0))));
     for(const a of r.ring){
      const f=.5+.5*r.side*a.x/r.half;
      const amount=r.blend*(edges[0]*f+edges[1]*(1-f));
      write(m,p,a.i,tmp.copy(a.v).addScaledVector(r.n,-amount));
     }
    }
    p.needsUpdate=true;g.computeVertexNormals();g.computeBoundingSphere();
   }
