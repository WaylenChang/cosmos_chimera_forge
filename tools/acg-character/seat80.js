    const nodes=[];
    for(const [j,r] of profile.entries()){
     if(role==='roen'&&!pad){
      const turn=S(20,23,j)*(1-S(26,30,j));
      const sleeve=reach*S(10,13,j)*(1-S(14,17,j));
      for(const a of r.ring){
       a.v.y-=.019*turn;
       a.v.x-=Math.sign(a.v.x)*.009*sleeve;
      }
     }
     const active=pad||(rain?j>=1&&j<=45:navy?j>=1&&j<=20:j>=1&&j<=34);
     const l={d:0,active},h={d:0,active};
     r.rails=[l,h];
     nodes.push(l,h);
     const xs=r.ring.map(a=>a.v.x),min=Math.min(...xs),span=Math.max(.001,Math.max(...xs)-min);
     for(const a of r.ring){
      chart(a.v);
      if(role==='roen'&&j>=24)a.v.axis.set(a.v.x,0,a.v.z).normalize();
      a.mix=(a.v.x-min)/span;
     }
    }
    const constraints=[];
    for(const [j,r] of profile.entries()){
     const next=profile[j+1]||r;
     if(!r.rails[0].active&&!next.rails[0].active)continue;
     const cuts=next===r?1:Math.max(3,Math.ceil(r.c.distanceTo(next.c)/.003));
     for(let k=0;k<cuts;k++){
      const w=k/cuts;
      for(const [i,a] of r.ring.entries()){
       const b=next.ring[i];
       const q=tmp.copy(a.v).lerp(b.v,w);
       chart(q);
       let height=surface(q)-q.radius;
       if(role==='roen'&&j>=23){
        const n=q.axis.copy(a.v.axis).lerp(b.v.axis,w).normalize();
        ray.origin.copy(q).addScaledVector(n,.044);ray.direction.copy(n).negate();
        let best=.074;
        for(const f of bins.get(Math.floor(q.x*20)+100*Math.floor(q.y*20))||[]){
         if(f.sleeve||q.x<f.x0||q.x>f.x1||q.y<f.y0||q.y>f.y1||q.z<f.z0||q.z>f.z1)continue;
         if(ray.intersectTriangle(f.a,f.b,f.c,false,hit))best=Math.min(best,ray.origin.distanceTo(hit));
        }
        height=best===.074?-.004:.044-best;
       }
       const need=height+(leather?.007:pad?.0036:.0019)
        +(role==='roen'?(j<=4?.0025:j<=8?.0017:j>=15&&j<=18?.0035:j>=23?.0018:0):navy&&!pad?(j===6||j===7?.002:j>=10&&j<=12?.0028*reach:j===14?.0015:0):0);
       if(need<-.028||need>.092)continue;
       const co=[(1-a.mix)*(1-w),a.mix*(1-w),(1-b.mix)*w,b.mix*w];
       const start=2*j;
       let norm=0;
       for(let t=0;t<4;t++){
        if(!nodes[start+t]?.active)co[t]=0;
        norm+=co[t]**2;
       }
       if(norm>.05)constraints.push({start,co,norm,need});
      }
     }
    }
    for(let k=0;k<14;k++){
     for(const [i,v] of nodes.entries())if(v.active){
      const a=nodes[i-2]?.d??v.d,b=nodes[i+2]?.d??v.d;
      v.next=Math.max(-.016,.77*v.d+.085*(a+b)+.06*nodes[i^1].d-.002);
     }
     for(const v of nodes)if(v.active)v.d=v.next;
     for(const {start,co,norm,need} of constraints){
      let diff=need;
      for(let t=0;t<4;t++)if(co[t])diff-=co[t]*nodes[start+t].d;
      if(diff<=0)continue;
      for(let t=0;t<4;t++)if(co[t]){
       const v=nodes[start+t];
       v.d=Math.min(rain?.042:.088,v.d+co[t]*diff/norm);
      }
     }
    }
    for(const [j,r] of profile.entries()){
     if(!r.rails[0].active)continue;
     for(const a of r.ring){
      const lift=r.rails[0].d*(1-a.mix)+r.rails[1].d*a.mix;
      a.v.addScaledVector(a.v.axis,lift);
      write(m,dst,a.i,tmp.copy(a.v));
     }
    }
    if(role==='roen')for(const item of view.fit35.pads){
     const {m:owner,g}=item,p=g.attributes.position;
     if(!owner.visible||Math.sign(p.getX(0))!==Math.sign(profile[10].c.x))continue;
     for(let i=0;i<p.count;i++){
      const q=owner.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(owner.matrixWorld).applyMatrix4(frame);
      q.x-=Math.sign(q.x)*reach*.062*S(.015,.08,q.z);
      chart(q);
      let peak=0;
      for(let k=-6;k<=6;k+=2)for(let l=-6;l<=6;l+=2){
       const i=W*(Math.round(q.row)+k)+Math.round(q.col)+l;
       peak=Math.max(peak,(map[i]||0)-.00045*Math.hypot(k,l));
      }
      q.addScaledVector(q.axis,Math.min(.088,Math.max(-.005,peak+.015-q.radius)));
      write(owner,p,i,q);
     }
     p.needsUpdate=true;g.computeVertexNormals();
    }
