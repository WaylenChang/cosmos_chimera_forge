// Only the current step owns staged results. Keep geometry at its original
// positions until all sleeve, pressure and panel readers have finished.
function stage394(record,apply){
 const {piece}=record,{g,p}=piece,n=g.attributes.normal;
 if(record.pending394)throw Error('Duplicate accessory projection');
 const position=p.array,normal=n.array;
 const staged=record.stage394??={p:position.slice(),n:normal.slice()};
 if(staged.p.length!==position.length||staged.n.length!==normal.length)throw Error('Changed accessory layout');
 try{
  p.array=staged.p;n.array=staged.n;
  apply(record);
  record.pending394=true;
 }finally{
  p.array=position;n.array=normal;
 }
}
function publish394(record){
 const {piece,stage394:staged}=record,{p,g,rest,normal}=piece,n=g.attributes.normal;
 if(!record.pending394)throw Error('Missing accessory projection');
 // The draw path is synchronous. Neither a later writer nor a remount
 // may be masked by publication of a staged mesh.
 for(let i=0;i<rest.length;i++){
  if(!Object.is(p.array[i],rest[i])||!Object.is(n.array[i],normal[i]))
   throw Error('Accessory changed after projection: '+piece.m.name);
 }
 p.array.set(staged.p);n.array.set(staged.n);
 record.pending394=false;
}
