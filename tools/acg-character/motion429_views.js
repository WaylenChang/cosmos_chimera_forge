(()=>{
 cancelAnimationFrame(frame);
 const fixed=window.playback96;
 fixed.stop();window.freeze=false;
 const keys=new Map([...asset.actualClips].map(([key,c])=>[c.name,key]));
 const frames=[],clip=CLIP429;
 window.freeze=true;
 try{
   const s=$('clipSelect');s.value=keys.get(clip);
   if(!s.value)throw Error(clip);
   s.dispatchEvent(new Event('change',{bubbles:true}));
 }finally{window.freeze=false}
 const v=views[0],n=Math.round(v.clip.duration*30);
 if(v.clip.name!==clip||n<1)throw Error('Wrong clip '+v.clip.name);
 const at=b=>new THREE.Vector3().setFromMatrixPosition(v.bones.get(b).matrixWorld);
 const picks=new Set([0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1]);
 const sheet=document.createElement('canvas'),w=318,h=328;
 sheet.width=w*picks.size;sheet.height=h*4;
 const ctx=sheet.getContext('2d'),canvas=renderer.domElement;
 const cols=[];
 function draw(j){
   const undo=[],mouth=asset.limitMouth&&prepareMouthDraw(v);
   try{
     for(const entry of v.meshes){
       const restore=prepareMorphDraw(entry);
       if(restore)undo.push(restore);
     }
     v.clone.traverseVisible(style416);
     renderer.setScissorTest(false);renderer.setViewport(0,0,canvas.width,canvas.height);
     const focus=at('Hips').lerp(at('Head'),.12);
     for(const [row,side] of [null,null,'Left','Right'].entries()){
       const center=side?at(side+'MiddleProximal'):focus;
       const radius=side?.156:1.22,x=radius*canvas.width/canvas.height;
       const eye=new THREE.OrthographicCamera(-x,x,radius,-radius,.01,12);
       eye.position.set(...[[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]][row]).add(center);
       eye.lookAt(center);eye.updateMatrixWorld();
       renderer.clear();renderer.render(v.scene,eye);
       const X=cols.length*w,Y=row*h;
       ctx.fillStyle='#dce5e8';ctx.fillRect(X,Y,w,h);
       ctx.drawImage(canvas,(canvas.width-canvas.height)/2,0,canvas.height,canvas.height,X,Y,w,w);
       ctx.fillStyle='#172234';ctx.fillRect(X,Y,w,21);
       ctx.fillStyle='#f0fbff';ctx.font='13px Consolas';
       ctx.fillText((side||['Front','Side'][row])+'  '+j+' / '+n,X+7,Y+15);
     }
     cols.push(j);
   }finally{
     for(const restore of undo)restore();if(mouth)mouth();
   }
 }
 for(let j=0;j<n;j++){
   const now=1000+1000*j/30;fixed.pump(now);
   while(fixed.due())fixed.pump(now);
   fixed.render();
   if(Math.abs(clock-j/30)>1e-6||v!==views[0]||v.clip.name!==clip)throw Error('Clock or clip '+j);
   const joints={};
   for(const [key,b] of v.bones)if(/^(Root|Hips|Spine|Chest|UpperChest|Neck|Head|((Left|Right)(Shoulder|UpperArm|LowerArm|Hand|UpperLeg|LowerLeg|Foot|Toes|(Index|Middle|Ring|Little|Thumb)(Proximal|Intermediate|Distal))))$/.test(key))joints[key]=[...at(key).toArray(),...b.quaternion.toArray()];
   frames.push({clock,time:v.mixer.existingAction(v.clip).time,joints});
   if(picks.has(j))draw(j);
 }
 if(cols.length!==picks.size)throw Error('Event out of range');
 return {clip,frames,cols,n,duration:v.clip.duration,jpeg:sheet.toDataURL('image/jpeg',.92)};
})()
