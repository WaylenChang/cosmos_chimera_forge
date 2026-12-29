// Inspect the static index in the same Chrome session as the fitting room.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/motion418');
const api='http://127.0.0.1:19383/json/';
(async()=>{
 const tab=await (await fetch(api+'new?about:blank',{method:'PUT'})).json();
 const ws=new WebSocket(tab.webSocketDebuggerUrl);
 try{
  await new Promise(r=>ws.onopen=r);
  let n=0;
  const call=(method,params={})=>new Promise((ok,fail)=>{
   ws.onmessage=e=>{let a=JSON.parse(e.data);if(a.id===n){clearTimeout(timer);a.error?fail(Error(a.error.message)):ok(a.result)}};
   const timer=setTimeout(()=>fail(Error(method)),15000);
   ws.send(JSON.stringify({method,params,id:++n}));
  });
  const run=async expression=>{const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.result.description);return r.result.value};
  await call('Page.navigate',{url:'http://127.0.0.1:19230/index418.html'});
  await new Promise(r=>setTimeout(r,600));
  const read=await run(`(async()=>{
    const sources=[...new Set(items.flatMap(r=>[r.main,...r.pads.map(x=>x[0])]))];
    for(const url of sources){let img=new Image();img.src=url;await img.decode()}
    const total=items.length;
    $('search').value='採礦';filter();const mine=[active.id,filtered.length];$('search').value='';
    $('type').value='長弓';filter();const bows=filtered.length;
    $('next').click();const after=active.id;
    $('type').value='';location.hash='';filter();
    return {total,mine,bows,after,sources:sources.length};
  })()`);
  console.log(read);assert.equal(read.total,159);assert.equal(read.mine[0],'chr_mine_pick');assert.equal(read.bows,4);
  for(const [width,height] of [[1240,900],[390,844]]){
   await call('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
   await run("select(items.find(i=>i.id==='chr_mine_pick'));scrollTo(0,0)");
   await new Promise(r=>setTimeout(r,280));
   assert(await run('document.documentElement.scrollWidth<=innerWidth'));
   const shot=await call('Page.captureScreenshot',{format:'jpeg',quality:88});
   fs.writeFileSync(path.join(root,'index'+width+'.jpg'),Buffer.from(shot.data,'base64'));
  }
 }finally{ws.close();await fetch(api+'close/'+tab.id)}
})().catch(e=>{console.error(e);process.exitCode=1});
