// Run the same extracted grid, including the independent triangle check,
// in a disposable blank tab of the existing dedicated room session.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const port=Number(process.env.ROOM_CDP_PORT);
assert(Number.isInteger(port)&&port>0&&port<=65535);
const api='http://127.0.0.1:'+port+'/json/';
const source=fs.readFileSync(0,'utf8');
const file=process.argv[2],data=JSON.parse(fs.readFileSync(file));
const survey=fs.readFileSync(path.resolve(path.dirname(file),'../survey.js'),'utf8');
const three=fs.readFileSync('vendor/three.min.js','utf8');
const snippet=(a,b)=>{
 const i=source.indexOf(a),j=source.indexOf(b,i);
 assert(i>=0&&j>i);
 return source.slice(i,j);
};
const run=`(sample)=>{
 const results=[sample], V=THREE.Vector3;
 const assert=(ok,msg)=>{if(!ok)throw Error(msg||'Replay assertion')};
 ${snippet('const smooth26=', 'const fs=')}
 ${snippet('const detector='," console.log(sample.motion")}
 }
 assert(totals.length===1&&totals[0][1].length===4);
 const [motion,before,after]=totals[0];
 assert(before.every((n,i)=>n===after[i]),'Contact mismatch '+motion);
 assert(peak<1e-5,'Position mismatch '+motion+' '+peak);
 return {motion,before,after,peakMM:peak,...(typeof timings205==="undefined"?{}:{timings205})};
}`;
async function main(){
 const tab=await(await fetch(api+'new?about:blank',{method:'PUT'})).json();
 const ws=new WebSocket(tab.webSocketDebuggerUrl);
 try{
  await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject});
  let id=0;
  function evaluate(expression){
   return new Promise((resolve,reject)=>{
    const key=++id;
    const timer=setTimeout(()=>reject(Error('Replay timeout')),60000);
    ws.onmessage=e=>{
     const v=JSON.parse(e.data);
     if(v.id!==key)return;
     clearTimeout(timer);
     if(v.error||v.result?.exceptionDetails)reject(Error(JSON.stringify(v).slice(0,800)));
     else resolve(v.result.result.value);
    };
    ws.send(JSON.stringify({id:key,method:'Runtime.evaluate',params:{expression,returnByValue:true}}));
   });
  }
  const browser=await evaluate(three+'\n;navigator.userAgent');
  await evaluate('const {tri,meshIds,survey}='+JSON.stringify({tri:data.tri,meshIds:data.meshIds,survey})+';const solve='+run+';true');
  const samples=[];
  for(const sample of data.results){
   assert.equal(sample.panels.length,4);
   assert.equal(sample.material.length,2);
   for(const m of sample.material)assert(m.post.length===2&&m.post.every(a=>a.length===2337*3));
   delete sample.pictures;
   const result=await evaluate('solve('+JSON.stringify(sample)+')');
   assert.equal(result.motion,sample.motion);
   samples.push(result);
  }
  console.log(JSON.stringify({browser,samples,vertices:samples.length*4*2337,peakMM:Math.max(...samples.map(s=>s.peakMM))}));
 }finally{
  ws.close();
  await fetch(api+'close/'+tab.id);
 }
}
main().catch(e=>{console.error(e);process.exitCode=1});
