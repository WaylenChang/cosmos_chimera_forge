/** Verify the actual 114 mount in an existing dedicated Chrome process. */
const {isDeepStrictEqual}=require("node:util");
const port=Number(process.env.ROOM_CDP_PORT);
if(!Number.isInteger(port)||port<1||port>65535)throw Error("Set ROOM_CDP_PORT");
const api="http://127.0.0.1:"+port+"/json/";
const url="http://127.0.0.1:18915/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk";
async function mount(){
 const tab=await(await fetch(api+"new?about:blank",{method:"PUT"})).json();
 const ws=new WebSocket(tab.webSocketDebuggerUrl);
 const pending=new Map();
 let seq=0;
 function send(method,params={}){
  return new Promise((resolve,reject)=>{
   const id=++seq;
   const timer=setTimeout(()=>reject(Error("CDP timeout "+method)),30000);
   pending.set(id,r=>{
    clearTimeout(timer);
    pending.delete(id);
    if(r.error)reject(Error(r.error.message));else resolve(r.result);
   });
   ws.send(JSON.stringify({id,method,params}));
  });
 }
 try{
  ws.onmessage=e=>{const r=JSON.parse(e.data);pending.get(r.id)?.(r)};
  await new Promise((ok,fail)=>{ws.onopen=ok;ws.onerror=fail});
  await send("Network.enable");
  await send("Network.setCacheDisabled",{cacheDisabled:true});
  const nav=await send("Page.navigate",{url});
  if(nav.errorText)throw Error(nav.errorText);
  const end=Date.now()+90000;
  while(Date.now()<end){
   await new Promise(r=>setTimeout(r,300));
   const r=await send("Runtime.evaluate",{expression:`typeof asset!=="undefined" && asset?.actualClips.size===159 &&
    asset.actualClips.has("clip:study:chr_sleeve_cycle") && currentKey.endsWith(":chr_protagonist_amemori_sumiha:astra_fit") &&
    views[0]?.bones.size===276 && views[0].bendBands && views[0].clip?.name==="chr_walk" &&
    views[0].fabric26?.parts.filter(q=>q.binding).length===4 &&
    ({layer:state.layer,outfit:Object.fromEntries(asset.outfit),role:asset.model.userData.rainProfile,bend:true})`,returnByValue:true});
   if(!r.result?.value)continue;
   if(!isDeepStrictEqual(r.result.value,JSON.parse(process.argv[2])))throw Error("Mount drift");
   console.log("Mounted 114: walk, 276 bones, 159 clips, four sleeve panels and default outfit");
   return;
  }
  throw Error("Mount timeout");
 }finally{
  ws.close();
  await fetch(api+"close/"+tab.id);
 }
}
mount().catch(e=>{console.error(e);process.exitCode=1});
