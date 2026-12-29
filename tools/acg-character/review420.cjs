// Check the local comparison in the existing room browser.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const root=path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/cloth420');
const origin='http://127.0.0.1:19383/json/';
async function check(){
 const files=new Set();
 for(const name of ['getup','atk_axe_1h_dash'])for(let j=0;j<=10;j++){
  $('action').value=name;$('seek').value=j;show();
  await Promise.all(panes.map(async p=>{await p.img.decode();files.add(p.img.src)}));
 }
 $('prev').click();if($('seek').value!=='9')throw Error('Step');
 panes[0].plane.dispatchEvent(new WheelEvent('wheel',{deltaY:-200,cancelable:true}));
 if(scale<=1)throw Error('Zoom');
 $('reset').click();
 return [files.size,scale,document.documentElement.scrollWidth-document.documentElement.clientWidth,innerWidth,$('error').textContent];
}
(async()=>{
 const tab=await (await fetch(origin+'new?about:blank',{method:'PUT'})).json();
 const ws=new WebSocket(tab.webSocketDebuggerUrl);
 await new Promise(r=>ws.onopen=r);
 let count=0,errors=[];
 const jobs=new Map();
 ws.onmessage=({data})=>{
  const msg=JSON.parse(data);
  if(msg.method==='Runtime.exceptionThrown')errors.push(msg.params.exceptionDetails);
  if(msg.id)jobs.get(msg.id)?.(msg);
 };
 function send(method,params={}){
  return new Promise((resolve,reject)=>{
   const id=++count;
   const timer=setTimeout(()=>reject(Error(method+' timeout')),15000);
   jobs.set(id,msg=>{jobs.delete(id);clearTimeout(timer);if(msg.error)reject(Error(msg.error.message));else resolve(msg.result)});
   ws.send(JSON.stringify({id,method,params}));
  })
 }
 async function ev(expression){
  const r=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
  if(r.exceptionDetails)throw Error(r.result.description);
  return r.result.value;
 }
 try{
  await send('Runtime.enable');await send('Page.enable');
  for(const [width,height] of [[1280,920],[390,760]]){
   await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
   await send('Page.navigate',{url:pathToFileURL(path.join(root,'compare420.html')).href});
   await new Promise(r=>setTimeout(r,400));
   await ev('Promise.all([...document.images].map(i=>i.decode())).then(()=>true)');
   const shot=await send('Page.captureScreenshot',{format:'png'});
   fs.writeFileSync(path.join(root,'review420-'+width+'.png'),Buffer.from(shot.data,'base64'));
   const result=await ev('('+check.toString()+')()');
   console.log(width,result);
   assert.deepEqual(result,[66,1,0,width,'']);
  }
  assert.deepEqual(errors,[]);
 }finally{ws.close();await fetch(origin+'close/'+tab.id)}
})().catch(e=>{console.error(e);process.exitCode=1});
