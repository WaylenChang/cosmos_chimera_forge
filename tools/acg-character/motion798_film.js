((row)=>{
 const engine=window.playback96;
 cancelAnimationFrame(frame);engine.stop();
 window.freeze=true;
 const select=(key,value)=>{
   const el=$('combat794-'+key);
   el.value=value;if(!el.value)throw Error('Bad pick '+key+' '+value);
   el.dispatchEvent(new Event('change',{bubbles:true}));
 };
 try{
   select('actions',row.clip);
   if(row.family==='dual'){
     select('right',row.right||'twin');
     select('left',row.left||'twin');
   }
 }finally{window.freeze=false;clock=0}
 const v=views[0],n=row.frames;
 if(v.clip.name!==row.clip||Math.round(30*v.clip.duration)!==n)throw Error('Unexpected take');
 const canvas=renderer.domElement,panel=document.createElement('canvas');
 panel.width=1280;panel.height=720;
 const ctx=panel.getContext('2d'),imgs=[],shots=[];
 const ink='#142934',mint='#95e3d0';
 const line=(x,y,w,h,color)=>{ctx.fillStyle=color;ctx.fillRect(x,y,w,h)};
 const title=(text,x,y,color,size=21,weight=600)=>{
   ctx.fillStyle=color;ctx.font=weight+' '+size+'px "Microsoft JhengHei",sans-serif';ctx.fillText(text,x,y);
 };
 const eye=(at,dir,radius,x,y,size)=>{
   const a=radius*canvas.width/canvas.height;
   const cam=new THREE.OrthographicCamera(-a,a,radius,-radius,.01,15);
   if(dir[1]===4)cam.up.set(-1,0,0);cam.position.set(...dir).add(at);cam.lookAt(at);cam.updateMatrixWorld();
   renderer.clear();renderer.render(v.scene,cam);
   const cut=Math.min(canvas.width,canvas.height);
   line(x,y,size,size,'#dce6e8');
   ctx.drawImage(canvas,(canvas.width-cut)/2,(canvas.height-cut)/2,cut,cut,x,y,size,size);
 };
 for(let i=0;i<n;i++){
   const now=1000+1000*i/30;engine.pump(now);while(engine.due())engine.pump(now);engine.render();
   if(Math.abs(clock-i/30)>1e-5||views[0]!==v||row.clip!==v.clip.name)throw Error('Time mismatch '+clock+' '+row.clip+' frame '+i);
   const undo=[],mouth=asset.limitMouth&&prepareMouthDraw(v);
   try{
     for(const entry of v.meshes){const restore=prepareMorphDraw(entry);if(restore)undo.push(restore)}
     v.clone.traverseVisible(style416);renderer.setScissorTest(false);renderer.setViewport(0,0,canvas.width,canvas.height);
     const center=new THREE.Vector3(0,row.height,row.depth).applyMatrix4(v.clone.matrixWorld);
     line(0,0,1280,720,ink);
     const wheel=row.clip==='chr_atk_dual_flurry',cross=row.clip==='chr_atk_dual_cross',spin=row.clip.includes('whirlwind');
     eye(center,wheel||cross?[0,0,4]:[1.38,.44,3.8],row.radius,0,0,640);
     eye(center,wheel?[0,4,0]:spin?[4,.03,0]:[-4,.32,.16],row.radius,640,0,640);
     line(639,0,2,640,'#a0b9bf');
     title(wheel||cross?'正面':'斜前方',22,36,ink,18);title(wheel?'俯視':'側面',662,36,ink,18);
     title('雨森   /   '+row.revision,24,689,mint,21);
     title(row.title,200,690,'#ffffff',25);
     const x=676,width=472;
     line(x,678,width,4,'#45616d');
     line(x,678,Math.round(width*i/(n-1)),4,mint);
     for(const f of row.events)line(x+Math.round(width*f/(n-1)),673,3,14,'#f1b468');
     title(String(i).padStart(3,'0')+' / '+String(n-1).padStart(3,'0'),1164,687,'#d2e8ed',18);
     imgs.push(panel.toDataURL('image/jpeg',.94).split(',')[1]);
     if(row.shield&&[row.event-6,row.event,row.event+5].includes(i)){
       const palm=new THREE.Vector3().setFromMatrixPosition(v.bones.get('LeftMiddleProximal').matrixWorld);
       line(0,0,1280,720,ink);eye(palm,[2.7,-.75,-1.9],.15,0,0,640);eye(palm,[-.24,.095,-.08],.15,640,0,640);
       title(row.title+'   /   盾後左手    '+i,26,688,mint);
       shots.push(panel.toDataURL('image/jpeg',.94).split(',')[1]);
     }
   }finally{for(const restore of undo)restore();if(mouth)mouth()}
 }
 return {clip:row.clip,imgs,shots};
})(ROW798)
