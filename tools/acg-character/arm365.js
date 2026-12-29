 function create365(){
  const api=cloth331,mem=api.memory.buffer;
  const faces=indices.flat().reduce((n,list)=>n+list.length/3,0);
  if(rows.length>32768||points.size>32768||faces>24576)return null;
  const vectors=Array.from(points.values()),offset=new Map(vectors.map((v,i)=>[v,i]));
  const byId=new Array(rows.length);
  const body=new Float64Array(mem,api.buf365(0),vectors.length*3);
  const arm=new Int32Array(mem,api.buf365(1),rows.length*4);
  const shell=new Float64Array(mem,api.buf365(2),12*N);
  const walls=new Int32Array(mem,api.buf365(3),faces*4);
  const enabled=new Int32Array(mem,api.buf365(4),W);
  const results=new Int32Array(mem,api.buf365(5),faces*2);
  let j=0;
  function flatten(node){
   if(!node.a){flatten(node.left);flatten(node.right);return}
   for(const row of node.a){
    byId[row.id]=row.p;
    for(const vertex of row.p)arm[j++]=offset.get(vertex);
    arm[j++]=row.id;
   }
  }
  flatten(root);
  if(j!==arm.length)throw Error('Incomplete arm tree');
  j=0;
  for(let f=0;f<2;f++)for(const ix of indices[f])for(let k=0;k<ix.length;k+=3){
   for(let l=k;l<k+3;l++){
    if(!(ix[l]>=0&&ix[l]<2*N))throw Error('Invalid sleeve index');
    walls[j++]=ix[l]+f*2*N;
   }
   walls[j++]=f;
  }
  if(j!==walls.length)throw Error('Incomplete sleeve topology');
  return {
   refit(){
    for(let i=0;i<vectors.length;i++)vectors[i].toArray(body,3*i);
    api.refit365(rows.length,vectors.length);
   },
   check(p,activeOnly,probe,reuse){
    for(let f=0;f<2;f++)for(let i=0;i<2*N;i++)p[f][i].toArray(shell,3*(2*N*f+i));
    if(activeOnly)enabled.set(active);
    const hits=api.check365(faces,+activeOnly,+probe,+reuse);
    data.pose[25]++;
    count.fill(0);
    for(const v of correction)v.setScalar(0);
    for(let i=0;i<hits;i++){
     const k=4*results[2*i],f=walls[k+3],base=f*2*N;
     a=p[f][walls[k]-base];b=p[f][walls[k+1]-base];c=p[f][walls[k+2]-base];
     const [x,y,z]=byId[results[2*i+1]];
     normal.subVectors(y,x).cross(e.subVectors(z,x)).normalize();
     origin.copy(x);
     const depth=normal.dot(origin)-Math.min(normal.dot(a),normal.dot(b),normal.dot(c));
     force.copy(normal).multiplyScalar(Math.min(.005,.001+Math.max(depth,0)));
     for(let j=k;j<k+3;j++){
      const col=walls[j]%W;
      correction[col].add(force);count[col]++;
     }
    }
    return hits;
   }
  };
 }
 const packed365=create365();
