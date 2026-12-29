// Reuse the 807B room audit and dedicated browser. Diagnostic runs are separate.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const variant=process.env.ROOM808||'808';
assert(/^(807b|808[a-z]?)$/.test(variant));
const root=path.resolve(__dirname,'../../Art/_incoming');
const stage=path.join(root,'astraArt18/fitting/motion'+variant);
const port=JSON.parse(fs.readFileSync(path.join(stage,'stage.json'))).port;
let base=fs.readFileSync(path.join(__dirname,'motion807_check.cjs'),'utf8');
const replace=(source,before,after)=>{
 assert.equal(source.split(before).length,2,before);
 return source.replace(before,()=>after);
};
base=replace(base,"'motion807'+suffix","'motion'+variant");
base=replace(base,"pilot?'pilot.json':'807.json'","variant==='807b'?'807.json':'808.json'");
base=base.replaceAll("'motion797/room807'+suffix","'motion797/room'+variant");
base=replace(base,"(pilot?19620:suffix==='c'?19622:suffix?19621:19619)","port");
base=replace(base,"new Function('require','__dirname','process',code)(require,__dirname,process);","return code;");
let code=new Function('require','__dirname','process','variant','port',base)(require,__dirname,process,variant,port);
if(['808b','808c','808d','808e'].includes(variant)){
 code=replace(code,"'work','wait','errors'","'work','wait','errors','rebases808','resets808','sweeps808'");
 code=replace(code,"const frame={now,calls",`const frame={now,
   swept:Object.values(paint).map(s=>s.sweeps808),moved:Object.values(paint).map(s=>s.rebases808),resets:Object.values(paint).map(s=>s.resets808),
   calls`);
 code=replace(code,"summary.everyLane=",`summary.transport=Object.fromEntries(Object.entries(end).map(([k,s])=>[k,[s.rebases808-start[k].rebases808,s.resets808-start[k].resets808]]));
 summary.everyLane=`);
}
if(process.env.WINDOW808){
 const duration=Number(process.env.WINDOW808);
 assert(Number.isInteger(duration)&&duration>=20000&&duration<=90000);
 code=replace(code,'if(now-marks[0].now>=20000)','if(now-marks[0].now>='+duration+')');
 code=replace(code,'performance.now()+73500','performance.now()+'+(duration+53500));
}
new Function('require','__dirname','process',code)(require,__dirname,process);
