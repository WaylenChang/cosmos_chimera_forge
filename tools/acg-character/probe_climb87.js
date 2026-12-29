 const results=[],pictures={};
 const panels=v.fabric26.parts.filter(q=>q.binding);
 if(panels.length!==4)throw Error('panel inventory');
 const clips=[...asset.actualClips];
 for(const name of ['chr_climb_idle','chr_climb_move']){
  const [id,c]=clips.find(([,c])=>c.name===name);
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  const n=Math.ceil(c.duration*12);
  function pose(t){
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,t));
   v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
  }
  for(let j=0;j<=n+1;j++){
   window.freeze=j!==n;
   const t=j%n*c.duration/n;
   pose(t);window.freeze=true;
   if(j===0||j===Math.floor(n*.5))pictures[name+j]=['lift','back','profile'].map(shot);
   const values=[];
   for(const q of panels){
    const m=q.mesh,g=m.geometry,p=g.attributes.position;
    const pts=Array.from({length:p.count},(_,i)=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld));
    // Approximate the forearm by the same stations as the fitting support.
    const sk=m.skeleton,idxArm=sk.bones.findIndex(b=>b.name===q.key+'LowerArm');
    const fore=new M().multiplyMatrices(sk.bones[idxArm].matrixWorld,sk.boneInverses[idxArm]);
    const sign=q.key==='Left'?1:-1;
    const line=new THREE.Line3(new V(sign*.324,1.325,0).applyMatrix4(fore),new V(sign*.431,1.325,0).applyMatrix4(fore));
    const nearest=new V();let armDistance=Infinity;
    for(let row=16;row<=40;row++)for(let c=36;c<=56;c++){
     const point=pts[57*row+c];
     armDistance=Math.min(armDistance,point.distanceTo(line.closestPointToPoint(point,true,nearest)));
    }
    const columns=[];
    for(const k of [14,22,30,38,46,52,56]){
     const pt=j=>pts[j*57+k];
     const heights=[0,5,10,15,20,25,30,35,40].map(i=>Math.round(1000*pt(i).y));
     let arc=0,up=0;
     for(let i=11;i<=40;i++){
      arc+=pt(i).distanceTo(pt(i-1));
      up+=Math.max(0,pt(i).y-pt(i-1).y);
     }
     columns.push({k,heights,arc,up,drop:pt(10).y-pt(40).y,root:pt(10).toArray(),end:pt(40).toArray()});
    }
    const idx=g.index.array,a=new V(),b=new V();
    let area=0;
    for(let i=0;i<idx.length;i+=3)area+=a.subVectors(pts[idx[i+1]],pts[idx[i]]).cross(b.subVectors(pts[idx[i+2]],pts[idx[i]])).length()/2;
    values.push({n:m.name,side:q.key,columns,area,armDistance});
   }
   results.push({name,j,t,values});
  }
 }
 const summary={};
 for(const name of ['chr_climb_idle','chr_climb_move'])for(const side of ['Left','Right']){
  const rows=results.filter(r=>r.name===name).flatMap(r=>r.values.filter(a=>a.side===side));
  summary[name+side]=[0,1,2,3,4,5,6].map(i=>Math.round(Math.min(...rows.map(r=>r.columns[i].drop))*1000));
 }
 return {summary,pictures,results};
})()
