 const blocks354=new Map();
 const stats354=window.frameStats354??={rows:0,batches:0};
 const view354=(k,n)=>new Float64Array(cloth331.memory.buffer,cloth331.data354(k),n);
 const bones354=view354(0,16*1024),bind354=view354(1,48),weights354=view354(2,4096*8),out354=view354(3,4096*25);
 function run354(matrices,table){
  if(!matrices.length||matrices.length>1024)throw Error('Material skeleton capacity');
  for(let i=0;i<matrices.length;i++)matrices[i].toArray(bones354,16*i);
  let blocks=blocks354.get(table);
  if(!blocks){
   blocks=[];
   for(const row of table.values()){
    let block=blocks[blocks.length-1];
    if(!block||block.m!==row.m||block.rows.length===4096){
     block={m:row.m,rows:[]};blocks.push(block);
    }
    block.rows.push(row);
   }
   blocks354.set(table,blocks);
  }
  for(const {m,rows} of blocks){
   m.bindMatrix.toArray(bind354);m.bindMatrixInverse.toArray(bind354,16);
   m.matrixWorld.toArray(bind354,32);
   for(let i=0;i<rows.length;i++){
    const {w,ids,k}=rows[i];
    for(let j=0;j<4;j++){
     weights354[8*i+j]=ids.array[k+j];
     weights354[8*i+j+4]=w.array[k+j];
    }
   }
   if(!cloth331.material354(rows.length,matrices.length))throw Error('Invalid material frame');
   for(let i=0;i<rows.length;i++){
    rows[i].f.fromArray(out354,25*i);rows[i].inverse.fromArray(out354,25*i+16);
   }
   stats354.batches++;stats354.rows+=rows.length;
  }
 }
