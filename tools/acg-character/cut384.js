// Topology belongs to one mounted map. Upload current offsets and inverses on every call.
const layouts384=new WeakMap();
function write384(map,nodes,columns,closed,t,p,api){
 if(nodes.length>512||p.itemSize!==3||p.normalized||!(p.array instanceof Float32Array)||p.count!==map.length)return false;
 let layout=layouts384.get(map);
 if(!layout){
  const records=new Map(),uv=new Float64Array(5*map.length);
  for(let j=0;j<map.length;j++){
   const {frame,index,next,i,a,b}=map[j];
   if(i!==j||index<0||next<0||Math.max(index,next)+columns>=nodes.length)return false;
   if(!records.has(frame))records.set(frame,records.size);
   uv.set([index,next,a,b,records.get(frame)],5*j);
  }
  if(records.size>4096)return false;
  layout={uv,frames:Array.from(records.keys())};layouts384.set(map,layout);
 }
 const mem=api.memory.buffer,view=(i,n)=>new Float64Array(mem,api.cut384(i),n);
 const grid=view(0,6*nodes.length),inv=view(1,9*layout.frames.length);
 const uv=view(2,4096*5),slip=view(3,4096*3),xyz=new Float32Array(mem,api.cut384(4),4096*3);
 const motion=closed?(t.slip322??=map.map(()=>new THREE.Vector3())):null;
 for(let i=0;i<nodes.length;i++){
  const q=nodes[i];
  q.shift.toArray(grid,6*i);
  if(closed){
   const v=t.carrier322[i].x;
   grid[6*i+3]=v.x-q.x.x;grid[6*i+4]=v.y-q.x.y;grid[6*i+5]=v.z-q.x.z;
  }
 }
 for(let i=0;i<layout.frames.length;i++)layout.frames[i].inv.toArray(inv,9*i);
 for(let start=0;start<map.length;start+=4096){
  const end=Math.min(start+4096,map.length);
  uv.set(layout.uv.subarray(start*5,end*5));
  xyz.set(p.array.subarray(start*3,end*3));
  api.write384(end-start,columns,+!!closed);
  p.array.set(xyz.subarray(0,3*(end-start)),3*start);
  if(closed)for(let j=start;j<end;j++)motion[j].fromArray(slip,3*(j-start));
 }
 window.waistStats351.written384+=map.length;
 return true;
}
