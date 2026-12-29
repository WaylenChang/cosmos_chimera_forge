   let slot=slots.find(s=>s.groups===groups);
   if(!slot){
    slot=slots[nextSlot++%slots.length];
    const {lengths,edges,ids}=slot;
    let i=0;
    for(let g=0;g<4;g++){
     lengths[g]=groups[g].length;
     for(const e of groups[g]){
      ids[2*i]=e.i;ids[2*i+1]=e.j;i++;
      edges[i++]=e.x;edges[i++]=e.y;edges[i++]=e.limit;edges[i++]=e.limit*e.limit;
     }
    }
    if(i>edges.length)throw Error('Tension capacity');
    slot.groups=groups;stats.uploads++;
   }
   const {edges,lengths}=slot;
