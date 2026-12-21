// Cup the closed crown of the bag into a lined recess. The crystals and
// their highlights share the original pouch rotation and support weights.
function seat67(mesh,position){
 const name=mesh.userData.name||mesh.name;
 const [base,suffix]=name.split('.');
 if(!['Crystal','Refraction','Satchel','Netting'].includes(base))return null;
 const p=position.clone(),cx=-.168525,cz=.1424;
 if(base==='Satchel'&&p.count!==312)throw Error('Unexpected satchel rings');
 const j=Number(suffix||0);
 const seats=[[-.016,.009], [.016,.009], [0,-.019]];
 const centers=[-.1826,-.1548,-.1389],bottom=[1.0507,1.0534,1.0388];
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
  if(base==='Crystal'||base==='Refraction'){
   p.setXYZ(i,x+cx+seats[j][0]-centers[j],y+1.0374-bottom[j],z+cz+seats[j][1]-.1458);
  }else if(base==='Satchel'){
   const row=Math.floor(i/24),a=i%24*Math.PI/12;
   if(row<5){
    const r=[.00024,.022,.0345,.0385,.044][row];
    const h=[1.0372,1.0372,1.0372,1.062,1.048][row];
    p.setXYZ(i,cx+r*Math.sin(a),h,cz+r*Math.cos(a));
   }
  }else if(base==='Netting'){
   const r=Math.hypot(x-cx,z-cz),w=THREE.MathUtils.smoothstep(y,1.032,1.063);
   if(w>0&&r>.01){
    const delta=w*(j===0?.005:.009);
    p.setXYZ(i,x+(x-cx)*delta/r,y,z+(z-cz)*delta/r);
   }
  }
 }
 return p;
}
