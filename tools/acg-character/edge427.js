  // The material coordinates run from the shoulder to the actual turned
  // edge, including the reverse face. Paint both on the moving silk itself.
  for(const q of pieces)if(/^(Cuff|Selvedge|Sleeve fold)/.test(name(q.mesh)))replace(q);
  const stride=57,rows=41,sheet=stride*rows;
  const maps=new Map();
  for(const q of silk){
   const g=q.geo,idx=g.index.array,faces=[],uv=g.attributes.uv;
   if(g.attributes.position.count!==2*sheet||idx.length!==9344*3||uv?.count!==2*sheet)
    throw Error('Sleeve topology drift');
   for(let k=0;k<idx.length;k+=3){
    const a=idx[k],b=idx[k+1],c=idx[k+2];
    if(Math.floor(a/sheet)!==Math.floor(b/sheet)||Math.floor(a/sheet)!==Math.floor(c/sheet)){
     const row=i=>Math.floor((i%sheet)/stride);
     if(row(a)===row(b)&&row(b)===row(c))continue;
    }
    faces.push(a,b,c);
   }
   for(let i=0;i<uv.count;i++)
    if(!(Math.abs(uv.getX(i)-i%stride/56)<1e-5))throw Error('Unexpected sleeve chart');
   g.setIndex(faces);
   // Keep this surface registered for pressure and moving-buffer readers.
   q.binding=g;
   const original=q.mesh.material,source=original.map;
   if(!source?.image?.width)throw Error('Sleeve texture unavailable');
   if(!maps.has(source)){
    const canvas=document.createElement('canvas');
    canvas.width=source.image.width;canvas.height=source.image.height;
    const ctx=canvas.getContext('2d');
    ctx.drawImage(source.image,0,0);
    const ink=facing.mesh.material.color.clone().convertLinearToSRGB();
    ctx.fillStyle='#'+ink.getHexString();
    ctx.fillRect(Math.round(canvas.width*52/56),0,canvas.width,canvas.height);
    const tex=new T.CanvasTexture(canvas);
    tex.encoding=source.encoding;tex.flipY=source.flipY;
    tex.wrapS=source.wrapS;tex.wrapT=source.wrapT;
    tex.anisotropy=source.anisotropy;
    maps.set(source,tex);
    cleanup.push(()=>tex.dispose());
   }
   const painted=original.clone();
   painted.map=maps.get(source);
   q.mesh.material=painted;
   cleanup.push(()=>{q.mesh.material=original;painted.dispose()});
  }
