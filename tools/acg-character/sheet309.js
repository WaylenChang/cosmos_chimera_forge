 // Sample the rendered pose in the same traversal used for measurements.
 function sheet309(){
  const canvas=document.createElement('canvas'),size=288;
  canvas.width=5*size;canvas.height=3*size;
  const ctx=canvas.getContext('2d'),cam=v.camera.clone();
  cam.aspect=1;cam.fov=33;cam.near=.03;cam.zoom=1;cam.updateProjectionMatrix();
  const render=(col,row,angle)=>{
   const focus=new V(0,.93,.06);
   cam.position.copy(focus).add(new V(Math.sin(angle)*3.85,.03,Math.cos(angle)*3.85));
   cam.up.set(0,1,0);cam.lookAt(focus);
   renderer.render(v.scene,cam);
   const dom=renderer.domElement;
   ctx.drawImage(dom,0,dom.height-w,w,w,col*size,row*size,size,size);
  };
  const n=Math.min(size,...renderer.getSize(new THREE.Vector2()).toArray());
  const w=n*renderer.getPixelRatio();
  return {
   sample(i,last){
    const cols=[0,1,2,3,4].filter(k=>Math.round(last*k/4)===i);
    if(!cols.length)return;
    const old=renderer.getViewport(new THREE.Vector4()),scissor=renderer.getScissorTest();
    try{
     renderer.setScissorTest(false);renderer.setViewport(0,0,n,n);
     for(const col of cols){
      render(col,0,0);render(col,1,-Math.PI/2);render(col,2,Math.PI*.79);
     }
    }finally{renderer.setViewport(old);renderer.setScissorTest(scissor)}
   },
   jpeg(){return canvas.toDataURL('image/jpeg',.89).split(',')[1]}
  };
 }
