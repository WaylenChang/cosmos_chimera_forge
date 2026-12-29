    const measure={};
    if(mode==='dressed'){
     const world=(m,i)=>m.boneTransform(i,new V().fromBufferAttribute(m.geometry.attributes.position,i)).applyMatrix4(m.matrixWorld);
     if(rain){
      for(const top of [false,true]){
       const label=top?'top':'under',m=get(top?'Lapel.001':'Lapel'),ret=m.children.find(h=>h.name==='Collar return '+label);
       const distances=[],area=[];
       const step=ret.geometry.attributes.position.count/(top?23:27);for(let j=0;j<ret.geometry.attributes.position.count;j+=step){
        const p=world(ret,j),q=world(ret,j+step-1);
        if(p.distanceTo(world(m,287+7*j/step+(top?6:0)))>.00001)throw Error('Return seam');
        distances.push(1000*p.distanceTo(q));
        if(j)for(let k=0;k<step-1;k++){
         const a=world(ret,j-step+k),b=world(ret,j-step+k+1),c=world(ret,j+k),d=world(ret,j+k+1);
         area.push(new THREE.Triangle(a,b,c).getArea()*1e6,new THREE.Triangle(b,d,c).getArea()*1e6);
        }
       }
       measure[label]=[Math.min(...distances),Math.max(...distances),Math.min(...area)];
      }
     }else if(roen){
      const h=v.meshes.map(e=>e.mesh).find(m=>m.visible&&m.name.startsWith('Hood')&&m.name.endsWith('_2'));
      measure.hood=[32,34,36,38,40].map(j=>[5,6,7].map(k=>Math.round(1000*h.geometry.attributes.position.getZ(8*j+k))));
     }else{
      const panel=get('Sailor lapel').children.find(m=>m.geometry.attributes.position.count===2725);
      const tri=new THREE.Triangle(),q=new V(),faces=[];
      for(const m of [shirt,get('Puffed cotton'),get('Puffed cotton.001')]){
       const g=m.geometry,idx=g.index.array,points=Array.from({length:g.attributes.position.count},(_,i)=>world(m,i));
       for(let i=0;i<idx.length;i+=3)faces.push(new THREE.Triangle(points[idx[i]],points[idx[i+1]],points[idx[i+2]]));
      }
      measure.edge=[];
      for(let row=20;row<=48;row+=2)for(const j of [row,108-row]){
       const p=world(panel,j*25+24);
       let best=Infinity;
       for(const t of faces)best=Math.min(best,t.closestPointToPoint(p,q).distanceToSquared(p));
       measure.edge.push(Math.round(Math.sqrt(best)*10000)/10);
      }
     }
    }
