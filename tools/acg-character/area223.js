 // Lump the area of each material cell onto its four stations. The
 // shared hem receives the contribution of both panels exactly once.
 const du223=new V(),dv223=new V(),cross223=new V();
 const all223=fixed.concat(free);
 for(const q of all223)q.area=0;
 for(const [f,sheet] of sheets.entries()){
  const p=rest[f];
  for(let r=1;r<=R;r++)for(let c=1;c<=C;c++){
   let area=0;
   for(let j=index(r-1,c-1);j<index(r,c-1);j+=W)for(let i=j;i<j+4;i++){
    du223.subVectors(p[i+W+1],p[i]);dv223.subVectors(p[i+W],p[i+1]);
    area+=.5*cross223.crossVectors(du223,dv223).length();
   }
   for(const q of [sheet[r-1][c-1],sheet[r-1][c],sheet[r][c-1],sheet[r][c]])q.area+=area*.25;
  }
 }
 const mean223=all223.reduce((s,q)=>s+q.area,0)/all223.length;
 for(const q of all223){
  if(!(q.area>0))throw Error('Invalid material area');
  q.inv=q.pin?0:mean223/q.area;
 }
 for(const link of links){
  const {a,b}=link;
  link.gain*=(a.pin||b.pin?1:2)/(a.inv+b.inv);
 }
