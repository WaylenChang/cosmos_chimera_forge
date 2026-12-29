"""Geometry changes for the unloaded study. Keep original viewer cleanup hooks."""
def fit(s, change):
    def edit(a,b):
        nonlocal s
        s=change(s,a,b)
    # Use the same hood surface for both walls, piping and the stitched return.
    edit('p.y+=.015*wide*(1-back)*t;', '''p.y+=.009*wide*(1-back)*t;
    p.y+=.023*back*t-.030*S(.62,.81,u)*S(.60,1,t);
    p.x*=1-.063*wide*(1-back)*t;
    p.z+=.012*back*t;
    const fold=S(.58,.84,u);
    p.y+=(foot.y+.084*t+.012*Math.sin(Math.PI*t)-.009*S(.89,1,u)*t-p.y)*fold;
    p.z+=(foot.z+Math.max(-.044,reach.z)*(1-Math.pow(1-t,1.75))+.007*t*t*t-p.z)*fold;''')
    edit('v.y-=neck*.012;', '''v.y-=neck*.012;
     v.y-=.024*(1-S(1.06,1.145,v.y));''')
    edit('reshape(m,()=>{});open62(m,48,true,false);','''reshape(m,v=>{
     const neck=S(1.327,1.395,v.y);
     v.y-=.023*neck*S(-.02,.07,v.z);
     const side=S(.062,.111,Math.abs(v.x));
     v.y-=.118*S(.080,.112,Math.abs(v.x))*S(1.232,1.395,v.y);
     v.x*=1+.135*side*S(1.21,1.272,v.y);
     v.z*=1+.38*side;

     v.z+=neck*(.006-.012*S(.01,.072,v.z));
    });open62(m,48,true,false);''')
    # Follow the blouse across the shoulder and narrow the rear standoff.
    edit('[[56,1381,72],[127,1380,64]]','[[54,1381,75],[125,1380,68]]')
    edit('[[57,1407,30],[134,1393,16]]','[[51,1403,31],[126,1390,18]]')
    edit('[[57,1410,-12],[134,1389,-40]]','[[51,1403,-12],[124,1378,-38]]')
    edit('[[49,1407,-43],[124,1374,-81]]','[[45,1404,-43],[119,1363,-73]]')
    edit('[[33,1408,-65],[114,1315,-104]]','[[31,1406,-65],[111,1320,-93]]')
    edit('[[17,1409,-75],[88,1290,-111]]','[[16,1407,-77],[89,1304,-105]]')
    edit('[[0,1410,-78],[0,1286,-112]]','[[0,1408,-80],[0,1301,-106]]')
    edit('const bulge=.009*Math.sin(t*Math.PI)+lift;', 'const bulge=.007*Math.sin(t*Math.PI)+lift;')
    edit('const top=find(\'Underlayer\'),hem=find(\'Elastic\');', """for(const n of ['Scarf','Scarf.001'])reshape(find(n),v=>{
   v.y-=.006*S(.045,.092,Math.abs(v.x));
   v.z-=.003*S(.045,.092,Math.abs(v.x));
  });
  const top=find('Underlayer'),hem=find('Elastic');""")
    edit('if(!band&&row<6)continue;', '''if(!band&&row<6){
     const neck=1-S(0,3,row);
     p.setY(i,p.getY(i)-.012*neck*S(0,.064,p.getZ(i)));
     const x=p.getX(i),side=S(.055,.108,Math.abs(x));
     const arm=S(.080,.108,Math.abs(x));
     p.setXYZ(i,x*(1+.024*arm*neck),p.getY(i)-.074*arm*S(1.195,1.346,p.getY(i)),p.getZ(i)*(1+.18*side*neck));
     const rear=(1-S(-.047,-.015,p.getZ(i)))*S(.048,.083,Math.abs(x));
     p.setZ(i,p.getZ(i)-.019*rear*S(1.267,1.329,p.getY(i)));
     continue;
    }''')
    edit('const index=(r,c)=>r*N+(c+N)%N;', '''const index=(r,c)=>r*N+(c+N)%N;
 // Allow room behind the shoulder blades for the fitted inner edge.
 for(let r=0;r<13;r++)for(let j=0;j<N;j++){
  const i=index(r,j),x=p.getX(i),z=p.getZ(i);
  const w=smooth26(2,5,r)*(1-smooth26(9,13,r))*smooth26(.024,.072,Math.abs(x))*(1-smooth26(-.050,-.005,z));
  p.setXYZ(i,x*(1+.045*w),p.getY(i),z-(.020+.006*smooth26(6,8,r))*w);
 }
 // Lower the front neckline along the original chest section.
 for(let r=0;r<6;r++)for(let j=0;j<N;j++){
  const i=index(r,j),front=smooth26(.007,.046,source.getZ(i));
  const q=r+4.65*front*(1-r/6),a=Math.floor(q),f=q-a;
  const v=new THREE.Vector3().fromBufferAttribute(source,index(a,j))
   .lerp(new THREE.Vector3().fromBufferAttribute(source,index(a+1,j)),f);
  if(front>0)p.setXYZ(i,v.x,v.y,v.z);
 }''')
    edit('for(let i=0;i<old.length;i+=3)if(Math.max(old[i],old[i+1],old[i+2])<N)ids.push(old[i],old[i+1],old[i+2]);',
         '// Leave the neckline open.')
    edit('if(role!==\'yeh_chengxi\')return;\n const lapel=',"""if(role==='amemori_sumiha'){
  // Join the underside of the standing collar to the actual jacket.
  // Copy both owners' skinning so the seam follows the bend.
  const coat=find('Kosode'),src=coat.geometry.attributes;
  for(const top of [false,true]){
   const m=find(top?'Lapel.001':'Lapel'),a=m.geometry.attributes;
   if(a.position.count!==574||src.position.count!==39126)throw Error('Collar topology');
   const rows=top?22:26,g=grid(1,rows),ids=[],weights=[];
   const used=new Set();
   for(let r=0;r<=rows;r++){
    const i=287+7*r+(top?6:0),p=new V().fromBufferAttribute(a.position,i);
    let best=Infinity,k=-1;
    const q=new V();
    for(let j=0;j<src.position.count;j++){
     const d=q.fromBufferAttribute(src.position,j).distanceToSquared(p);
     if(d<best&&!used.has(j)){best=d;k=j}
    }
    used.add(k);if(best>.025**2)throw Error('Collar support');
    for(const [b,h,dst] of [[a,i,2*r],[src,k,2*r+1]]){
     g.attributes.position.setXYZ(dst,b.position.getX(h),b.position.getY(h),b.position.getZ(h));
     for(let c=0;c<4;c++){
      ids.push(b.skinIndex.array[4*h+c]);weights.push(b.skinWeight.array[4*h+c]);
     }
    }
   }
   g.setAttribute('skinIndex',new T.Uint16BufferAttribute(ids,4));
   g.setAttribute('skinWeight',new T.Float32BufferAttribute(weights,4));
   g.computeVertexNormals();
   const mat=plain(m);
   attach(m,g,mat,true).name='Collar return '+(top?'top':'under');
   updates.push(()=>mat.color.copy(m.material.color));
  }
 }
 if(role!=='yeh_chengxi')return;
 const lapel=""")
    edit(' const priorVisibility=applyVisibility;', """const unloaded77=new WeakSet();
 const priorVisibility=applyVisibility;""")
    edit("   if(meta?.rigRevision==='40b')apply40b(view,time,meta.rainProfile);", """  if(view===views[0]&&meta?.rainProfile&&asset.outfit&&!unloaded77.has(asset.outfit)){
   asset.outfit.set('pack','off');
   unloaded77.add(asset.outfit); applyVisibility();
  }
   if(meta?.rigRevision==='40b')apply40b(view,time,meta.rainProfile);""")
    edit("const neck=roen?1.393:1.346;", "const neck=roen?(inner&&!middle?1.367:1.393):1.346;")
    edit('const ids=[];\n for(let r=0;r<21;r++)', """// Carry the back stripe and hem around the lumbar curve.
 for(let r=12;r<22;r++)for(let j=0;j<N;j++){
  const i=index(r,j),x=p.getX(i),z=p.getZ(i);
  const w=smooth26(12,19,r)*(1-smooth26(-.079,-.012,z));
  const side=smooth26(.055,.105,Math.abs(x))*(1-smooth26(.11,.136,Math.abs(x)));
  const back=smooth26(11,18,r)*(1-smooth26(-.035,.006,z));
  p.setXYZ(i,x*(1+.044*w+.097*side*back),p.getY(i),z-.012*w-.021*side*back);
 }
 const ids=[];
 for(let r=0;r<21;r++)""")
    edit('p.z-=.029*back*Math.sin(Math.PI*t);','p.z-=.013*back*Math.sin(Math.PI*t);')
    edit('p.y+=wide*(.013-.048*back)*Math.sin(Math.PI*t);','p.y+=wide*(.013-.031*back)*Math.sin(Math.PI*t);')
    edit('p.z+=.016*back*t*t;', 'p.z+=.004*back*t*t;')
    edit('if(!openJacket&&!openFront&&y>hem&&y<neck&&x<(roen ? .139 : .12))continue;',"""const sleeveless=!outer&&(roen?inner&&!middle:yeh&&middle&&!inner);
    const half=sleeveless ? (roen?.136:.119)-(roen?.068:.048)*smooth26(1.247,roen?1.365:1.321,y) : (roen?.139:.12);
    const neckline=sleeveless&&yeh ? 1.333 : neck;
    if(!openJacket&&!openFront&&y>hem&&y<neckline&&x<half)continue;""")
    edit(' const shapes=role===', """// Follow the posed torso at each armhole.
 function seat77(m,cols,rows){
  const a=m.geometry.attributes,b=find('Fitting surface').geometry.attributes;
  const p=a.position,q=b.position;
  for(let i=0;i<rows*cols;i++){
   const x=p.getX(i),y=p.getY(i),z=p.getZ(i),side=Math.sign(z);
   if(Math.abs(z)<.020||y<1.245||Math.abs(x)>.112)continue;
   let k=-1,best=Infinity;
   for(let j=0;j<q.count;j++){
    const dx=q.getX(j)-x,dy=q.getY(j)-y;
    if(Math.abs(dx)>.008||Math.abs(dy)>.008||q.getZ(j)*side<.018)continue;
    const cost=dx*dx+dy*dy;
    if(cost<best){best=cost;k=j}
   }
   if(k<0)continue;
   const weight=S(1.245,1.277,y)*S(.020,.032,Math.abs(z));
   const support=q.getZ(k)+side*(.005+.001*S(.05,.09,Math.abs(x)));
   p.setZ(i,z+(support-z)*weight);
   if(weight>.9&&(role==='roen'||z>0)){
    for(const key of ['skinIndex','skinWeight']){
     a[key].array.set(b[key].array.subarray(4*k,4*k+4),4*i);
    }
   }
  }
  m.geometry.computeVertexNormals();m.geometry.computeBoundingSphere();
 }
 const shapes=role===""")
    edit('open62(m,48,true,false);','open62(m,48,true,false);seat77(m,48,2);')
    edit('seam62(top,480,hem,0,40);','seat77(top,40,5);seam62(top,480,hem,0,40);')
    edit('v.z+=bulge*Math.cos(angle*Math.PI)-.011*S(.7,.94,angle)*(1-S(.26,.7,t));','''v.z+=bulge*Math.cos(angle*Math.PI)-.011*S(.7,.94,angle)*(1-S(.26,.7,t));
    v.z-=.006*S(.63,.78,angle)*(1-S(.87,.99,angle))*S(.12,.47,t);
    v.z-=.003*S(.72,.83,angle)*(1-S(.4,.75,t));''')
    return s
