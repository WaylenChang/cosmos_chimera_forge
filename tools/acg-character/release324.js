// Move slack along the local weft toward the less loaded neighbour.
// The caller projects onto the contact plane and applies friction once.
function release324(nodes,index,q,slack,rows,force,rail){
 const {r,c,slip322:s}=q;
 if(!slack||!s.load)return;
 const a=nodes[index(r,c-1)],b=nodes[index(r,c+1)];
 const left=a.slip322.load,right=b.slip322.load;
 const gradient=(left-right)/(.0003+left+right+s.load);
 rail.subVectors(b.x,a.x).normalize();
 rail.addScaledVector(s.normal,-rail.dot(s.normal));
 force.addScaledVector(rail,12*slack*gradient*r/rows);
}
