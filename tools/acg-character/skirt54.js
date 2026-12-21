  // Rasterize a conservative side envelope of the posed skirt and sling.
  // Bilinear lookup lets a moving fold slide across cell boundaries.
  function skirt(){
   const center=v.bones.get("Hips").getWorldPosition(new V());
   const n=72,step=.012,grid=new Float32Array(n*n),p=new V();
   v.clone.traverseVisible(m=>{
    if(!m.isSkinnedMesh||m.userData.wardrobeSlot!=='bottoms')return;
    const a=m.geometry.attributes.position;
    for(let i=0;i<a.count;i++){
     m.boneTransform(i,p.fromBufferAttribute(a,i)).applyMatrix4(m.matrixWorld);
     const y=(p.y-.54)/step,z=p.z/step+n/2;
     if(y<0||y>=n||z<0||z>=n)continue;
     for(let b=Math.max(0,Math.floor(y)-3);b<=Math.min(n-1,y+3);b++)
      for(let c=Math.max(0,Math.floor(z)-3);c<=Math.min(n-1,z+3);c++){
       const x=Math.abs(p.x-center.x)+.009-.0018*((b-y)**2+(c-z)**2);
       grid[b*n+c]=Math.max(grid[b*n+c],x);
      }
    }
   });
   return p=>{
    const y=(p.y-.54)/step,z=p.z/step+n/2;
    if(y<0||z<0||y>=n-1||z>=n-1)return 0;
    const i=Math.floor(y),j=Math.floor(z),k=i*n+j,t=y-i,u=z-j;
    return (1-t)*((1-u)*grid[k]+u*grid[k+1])+t*((1-u)*grid[k+n]+u*grid[k+n+1]);
   };
  }
