// Inspect all 36 precise deep links on the shared 19383 browser.
const fs=require('node:fs'),assert=require('node:assert/strict'),tab=require('../../cdp.cjs');
const dir='.local/rebuild40/poles/K/',plan=JSON.parse(fs.readFileSync(dir+'plan.json'));
function snapshot(row){
 const s=$=>document.getElementById($);
 const before=JSON.stringify(localStorage);
 play(false);
 const part=flow.parts.find(v=>v.id===row.name);
 if(!part||Math.abs(part.start*120-row.offset)>1e-5)throw Error('unexpected segment '+row.name);
 const index=row.offset+row.tick,initial=S.cursor*S.duration*120;
 if(Math.abs(initial-index)>.02)throw Error('frame '+initial+' vs '+index);
 const board=document.createElement('canvas'),ctx=board.getContext('2d'),width=268,height=223;
 board.width=width*5;board.height=height*2;
 const times=[-2,-1,0,1,2],poses=[];
 for(const [i,dt] of times.entries()){
   go(index+dt);draw();
   const pair=[];
   for(let n=0;n<2;n++){
     const v=S.views[n],h=canvas.height,w=canvas.width/2,f=Math.min(w/width,h/height);
     if(v.bound!==row.name)throw Error('bound '+v.bound+' vs '+row.name);
     const t=v.action.time*120;
     if(Math.abs(t-row.tick-dt)>.05)throw Error('clock '+t+' vs '+(row.tick+dt));
     const world=toolOf(v).matrixWorld.elements;
     if(!world.every(Number.isFinite))throw Error('nonfinite');
     pair.push([t,...world.slice(12,15)]);
     ctx.drawImage(canvas,w*n+(w-f*width)/2,(h-f*height)/2,f*width,f*height,i*width,n*height,width,height);
     ctx.fillStyle='#0c1d27cc';ctx.fillRect(i*width+5,n*height+5,79,23);
     ctx.fillStyle=dt?'#eef8ff':'#77f3cc';ctx.font='bold 14px sans-serif';
     ctx.fillText((n?'K':'J')+'    '+(row.tick+dt),i*width+12,n*height+21);
   }
   poses.push(pair);
 }
 return {poses,initial,storage:before===JSON.stringify(localStorage),revisions:S.views.map(v=>v.row.revision),jpg:board.toDataURL('image/jpeg',.91).split(',')[1]};
}
(async()=>{
 const report=[],additional=[];
 const traces=JSON.parse(fs.readFileSync(dir+'traces.json'));
 for(const row of plan){
    const url=row.url+'&frame='+(row.tick+row.offset);
    await tab(url,async({wait,ev})=>{
        await wait('window.compare?.ready',30000);
        const {jpg,...data}=await ev('('+snapshot.toString()+')('+JSON.stringify(row)+')');
        assert.deepEqual(data.revisions,[23,24]);assert(data.storage);
        const image='focus-'+String(row.i).padStart(2,'0')+'.jpg';
        fs.writeFileSync(dir+image,Buffer.from(jpg,'base64'));
        report.push({...row,...data,url,image});console.log(row.i,row.stem,row.name,row.tick);
        const r=traces[row.i-1];
        for(const tick of new Set([...r.before,...r.after])){
          if(tick===row.tick)continue;
          const t={...row,tick};
          await ev('go('+(row.offset+tick)+');draw();true');
          const extra=await ev('('+snapshot.toString()+')('+JSON.stringify(t)+')');
          assert.deepEqual(extra.revisions,[23,24]);assert(extra.storage);
          const image='peak-'+row.i+'-'+tick+'.jpg';
          fs.writeFileSync(dir+image,Buffer.from(extra.jpg,'base64'));
          delete extra.jpg;
          additional.push({i:row.i,tick,image,...extra});
        }
    },[1380,805]);
 }
 fs.writeFileSync(dir+'additional.json',JSON.stringify(additional,null,1));
 fs.writeFileSync(dir+'focus.json',JSON.stringify(report,null,1));
})().catch(e=>{console.error(e);process.exitCode=1});
