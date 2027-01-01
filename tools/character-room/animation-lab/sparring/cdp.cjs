// Reuse the project's dedicated Chrome. Only the new, owned tab is closed.
const api='http://127.0.0.1:19383/json/';
const delay=ms=>new Promise(ok=>setTimeout(ok,ms));
async function withTab(url,callback,size=[1240,780]){
 const tab=await fetch(api+'new?about:blank',{method:'PUT'}).then(r=>r.json());
 const ws=new WebSocket(tab.webSocketDebuggerUrl),queue=new Map(),errors=[];
 let serial=0;
 try {
  await new Promise((ok,fail)=>{ws.onopen=ok;ws.onerror=fail});
  ws.onmessage=({data})=>{
   const {id,result,error,method,params}=JSON.parse(data);
   if(id)queue.get(id)?.(result,error);
   if(method==='Runtime.exceptionThrown') errors.push(params.exceptionDetails.exception?.description||params.exceptionDetails.text);
  };
  const send=(method,params={})=>new Promise((ok,fail)=>{
   const id=++serial,timer=setTimeout(()=>fail(Error(method+' timeout')),90000);
   queue.set(id,(r,e)=>{clearTimeout(timer);queue.delete(id);e?fail(Error(JSON.stringify(e))):ok(r)});
   ws.send(JSON.stringify({method,params,id}));
  });
  const ev=async expression=>{
   const reply=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
   if(reply.exceptionDetails) throw Error(reply.result.description||reply.exceptionDetails.text);
   return reply.result.value;
  };
  const wait=async (condition,ms=70000)=>{
   const end=Date.now()+ms;
   while(Date.now()<end){
    if(errors.length)throw Error(errors[0]);
    if(await ev(condition))return;
    await delay(180);
   }
   throw Error(condition+' did not become true');
  };
  const resize=(width,height)=>send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  await send('Runtime.enable');await send('Page.enable');await resize(...size);
  await send('Page.navigate',{url});
  await callback({ev,wait,send,resize,delay,errors});
  if(errors.length)throw Error(errors.join('\n').slice(0,900));
 }finally{ws.close();await fetch(api+'close/'+tab.id)}
}
module.exports=withTab;

