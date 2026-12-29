// Match the bundled Three.js accumulation order, including Float32 rounding.
// Custom normal methods may temporarily restore a different draw index.
function normals94(g){
 const {position:p,normal:n}=g.attributes,index=g.index;
 if(g.computeVertexNormals!==THREE.BufferGeometry.prototype.computeVertexNormals||
    !index||!n||!p||p.itemSize!==3||n.itemSize!==3||n.count!==p.count||
    p.isInterleavedBufferAttribute||n.isInterleavedBufferAttribute||index.isInterleavedBufferAttribute||
    !(p.array instanceof Float32Array)||!(n.array instanceof Float32Array))
  return g.computeVertexNormals();
 const v=p.array,a=n.array,ids=index.array;
 a.fill(0);
 for(let j=0;j<ids.length;j+=3){
  const i=3*ids[j],k=3*ids[j+1],l=3*ids[j+2];
  const x=v[l]-v[k],y=v[l+1]-v[k+1],z=v[l+2]-v[k+2];
  const u=v[i]-v[k],w=v[i+1]-v[k+1],h=v[i+2]-v[k+2];
  const nx=y*h-z*w,ny=z*u-x*h,nz=x*w-y*u;
  a[i]+=nx;a[i+1]+=ny;a[i+2]+=nz;
  a[k]+=nx;a[k+1]+=ny;a[k+2]+=nz;
  a[l]+=nx;a[l+1]+=ny;a[l+2]+=nz;
 }
 for(let i=0;i<a.length;i+=3){
  const x=a[i],y=a[i+1],z=a[i+2];
  const r=1/(Math.sqrt(x*x+y*y+z*z)||1);
  a[i]=x*r;a[i+1]=y*r;a[i+2]=z*r;
 }
 n.needsUpdate=true;
}

// Only the grouping survives a pose change. Rebuild it on a skin edit.
function groups94(piece){
 const {skinIndex:s,skinWeight:w}=piece.g.attributes;
 const old=piece.groups94;
 if(old&&old.s===s&&old.w===w&&old.sv===s.version&&old.wv===w.version)return old.ids;
 const ids=[],groups=new Map();
 for(let i=0;i<s.count*4;i+=4){
  const key=s.array.subarray(i,i+4).join(',')+'/'+w.array.subarray(i,i+4).join(',');
  let group=groups.get(key);
  if(!group){
   group={forward:new THREE.Matrix4(),inverse:new THREE.Matrix4()};
   groups.set(key,group);
  }
  ids.push(group);
 }
 piece.groups94={s,w,sv:s.version,wv:w.version,ids};
 return ids;
}
