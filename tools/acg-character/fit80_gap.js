 const tri=new T.Triangle(),near=new V();
 for(const s of straps.filter(o=>/^Shoulder (strap|harness)/.test(o.n))){
  const rain=s.ps.length===854,navy=s.ps.length===440,w=rain?7:navy?20:12;
  const start=rain?3:navy?2:4,end=rain?41:navy?16:32;
  const box=new T.Box3().setFromPoints(s.ps).expandByScalar(.08);
  const root=tree79(garments.concat(wear).flatMap(g=>g.faces.filter(f=>box.intersectsBox(f.box))));
  function gap(pt){
   let best=.08;
   function search(n){
    if(n.box.distanceToPoint(pt)>best)return;
    if(n.faces){
     for(const f of n.faces){
      if(f.box.distanceToPoint(pt)>best)continue;
      tri.set(...f.pts).closestPointToPoint(pt,near);
      best=Math.min(best,pt.distanceTo(near));
     }
    }else{search(n.l);search(n.r)}
   }
   search(root);return Math.round(best*10000)/10;
  }
  const rails=rain?[[0,427],[6,433],[3,430]]:navy?[[0,2,18],[8,10,12],[5,15]]:[[2,4],[8,10],[0,6]];
  const rows=[];
  for(let j=start;j<=end;j++){
   const ds=rails.map(ids=>Math.min(...ids.map(k=>gap(s.ps[j*w+k]))));
   rows.push([j,ds[0],ds[1],Math.min(...ds)]);
  }
  contact.push(rows);
 }
