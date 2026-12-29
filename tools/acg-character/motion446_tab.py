"""Keep the foreground fitting run in the same browser untouched during a second review."""

from motion429_rig import require

BACKGROUND = """async function secondaryTab(api){
 const client=new WebSocket((await(await fetch(api+'version')).json()).webSocketDebuggerUrl);
 await new Promise((ok,fail)=>{client.onopen=ok;client.onerror=fail});
 try{
   let result=await new Promise((ok,fail)=>{
     const timer=setTimeout(()=>fail(Error('Tab creation timeout')),5000);
     client.onmessage=e=>{const r=JSON.parse(e.data);if(r.id===1){clearTimeout(timer);r.error?fail(Error(JSON.stringify(r.error))):ok(r.result)}};
     client.send(JSON.stringify({id:1,method:'Target.createTarget',params:{url:'about:blank',background:true}}));
   });
   const tab=(await(await fetch(api+'list')).json()).find(x=>x.id===result.targetId);
   if(!tab)throw Error('Background tab not found');
   return tab;
 }finally{client.close()}
}"""


def isolated(raw):
    a = b'const tab=await(await fetch(api+"new?about:blank",{method:"PUT"})).json();'
    b = b"await send('Network.enable');"
    require(raw.count(a) == 1 and raw.count(b) == 1, "verify hooks")
    return raw.replace(
        a, BACKGROUND.encode() + b"\n const tab=await secondaryTab(api);"
    ).replace(
        b, b"await send('Emulation.setFocusEmulationEnabled',{enabled:true});" + b
    )
