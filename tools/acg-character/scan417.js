(async()=>{
 cancelAnimationFrame(frame);
 const fixed=window.playback96;
 fixed.stop();window.freeze=false;
 const spec=CATALOG,filter=FILTER;
 const keys=new Map([...asset.actualClips].map(([key,c])=>[c.name,key]));
 const extra=[...keys.keys()].filter(k=>!spec[k]),missing=Object.keys(spec).filter(k=>!keys.has(k));
 const names=[...Object.keys(spec).filter(k=>keys.has(k)),...extra].filter(k=>!filter.length||filter.includes(k.slice(4)));
 if(filter.some(id=>!names.includes('chr_'+id)))throw Error('Unknown clip filter');
 const joints=['Hips','Head','UpperChest',...['Left','Right'].flatMap(s=>['UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot','Toes'].map(k=>s+k))];
 let now=1000,ticks=0;
 const clips={},images=[],sheet=document.createElement('canvas'),ctx=sheet.getContext('2d');
 const W=315,H=315;
 sheet.width=W*5;sheet.height=H*6;
 for(const [idx,k] of names.entries()){
  selectMotion(keys.get(k));
  const v=views[0],c=v.clip;
  if(c.name!==k)throw Error(k);
  v.transition=null; yaw=.28;zoom=/sweep|scythe/.test(k)?.49:/staff|fish|spear|2h|banner|ranged|scythe|axe/.test(k)?.59:.88;
  const n=Math.round(c.duration*30),ev=spec[k]?.[2]?.[0]?.frame??Math.floor(n/2),shot=Math.min(n-1,ev);
  const entry=clips[k]={n,ev,rows:[],gear:[]};
  for(let j=0;j<n;j++){
   fixed.pump(now);while(fixed.due())fixed.pump(now);
   if(Math.abs(clock-j/30)>1e-6)throw Error(k+' clock '+clock+' '+j);
   if(!j){
    if(v.gear417)await new Promise(r=>setTimeout(r,12));
    for(let i=0;i<100&&v.studioPropId&&!v.studioProp;i++)await new Promise(r=>setTimeout(r,20));
    if(v.studioPropId&&!v.studioProp)throw Error('Missing '+v.studioPropId);
   }
   const vec=b=>new THREE.Vector3().setFromMatrixPosition(b.matrixWorld).toArray().map(x=>Math.round(x*1000));
   const row=joints.map(key=>v.bones.get(key)?vec(v.bones.get(key)):null);
   if(!row.flat().every(x=>x===null||Number.isFinite(x)))throw Error(k+' '+j);
   entry.rows.push(row);
   if(v.gear417){
    const gear=v.gear417;
    entry.error=Math.max(entry.error||0,...gear.gaps);
    (entry.props??=[]).push(gear.items.map(o=>{
      o.updateWorldMatrix(true,true);
      return [o.children.length,...vec(o),...o.quaternion.toArray().map(x=>Math.round(10000*x))];
    }));
   }
   if(v.studioFlight?.place){
    v.studioProp.updateWorldMatrix(true,true);
    const box=new THREE.Box3().setFromObject(v.studioProp);
    (entry.placement??=[]).push([j,v.studioProp.parent===v.scene,box.min.y,box.getCenter(new THREE.Vector3()).z]);
   }
   if(j===shot){
    fixed.render();
    entry.prop=v.studioProp?.name;entry.gear=v.gear417?.items.map(i=>i.name)||[];
    const a=renderer.domElement,x=idx%5*W,y=Math.floor(idx%30/5)*H;
    ctx.fillStyle='#182433';ctx.fillRect(x,y,W,H);
    const s=Math.min(W/a.width,(H-21)/a.height);
    ctx.drawImage(a,x+(W-a.width*s)/2,y,a.width*s,a.height*s);
    ctx.fillStyle='white';ctx.font='13px monospace';ctx.fillText(k.slice(4)+' '+j,x+4,y+H-6,W-8);
    if(idx%30===29||idx===names.length-1){images.push(sheet.toDataURL('image/jpeg',.91));ctx.clearRect(0,0,sheet.width,sheet.height)}
   }
   ticks++;now+=1000/30;
  }
  console.log('audit417', [idx+1,names.length,k,ticks].join(' '));
  now+=100;
 }
 return {summary:{missing,extra,ticks,count:names.length,joints},clips,images};
})()
