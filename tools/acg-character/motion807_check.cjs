// Exercise the original 806 transport test without modifying the control.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const pilot=process.argv.includes('--pilot');
const suffix=pilot?'':process.env.AMEMORI807_C==='1'?'c':process.env.AMEMORI807_B==='1'?'b':'';
const root=path.resolve(__dirname,'../../Art/_incoming');
const folder=path.join(root,'astraArt18/fitting',pilot?'motion807pilot':'motion807'+suffix);
const data=JSON.parse(fs.readFileSync(path.join(folder,pilot?'pilot.json':'807.json'),'utf8'));
const size=pilot?694:1+JSON.parse(fs.readFileSync(path.join(root,'motion797/room807'+suffix+'/plan.json'),'utf8')).total;
const source=fs.readFileSync(path.join(__dirname,'motion806_check.cjs'),'utf8');
let code=source;
function change(old,next){
 assert.equal(code.split(old).length,2,old);
 code=code.replace(old,()=>next);
}
change("motion797/room806",pilot?'motion807/pilot':'motion797/room807'+suffix);
change('19617:19618','19618:'+(pilot?19620:suffix==='c'?19622:suffix?19621:19619));
change('actualClips.size===694','actualClips.size==='+size);
change("console.log(mode,out);","console.log(mode,out);save('pins',"+JSON.stringify(data.inputs)+");");
change("save('timing',result);console.log(result.summary);","save('timing',result);console.log(result.summary);if(!result.summary.pass)process.exitCode=2;");
change("if(i>180)throw Error('Mount timed out');",`if(i===30||i===90)console.log('mount status',await ev("({href:location.href,entries:typeof asset==='undefined'?null:asset?.actualClips?.size,view:typeof views==='undefined'?null:views[0]?.clip?.name,ui:document.body.innerText.slice(0,320)})"));if(i>180){await shot('timeout');throw Error('Mount timed out')}`);
change("const frame={now,t:clock",`const frame={now,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,
  lanes:Object.values(paint).map(w=>w.sent===w.done&&!w.errors?w.done:-1),t:clock`);
change("return {summary,marks,start,end,warm};",`summary.everyLane=marks.every((m,i)=>m.lanes.length===3&&m.lanes.every((n,j)=>n>0&&n===marks[0].lanes[j]+i));
 summary.drawRange=['calls','triangles'].map(k=>[Math.min(...marks.map(m=>m[k])),Math.max(...marks.map(m=>m[k]))]);
 summary.clips=[...new Set(marks.map(m=>m.clip))];
 summary.pass=summary.pass&&summary.everyLane&&summary.drawRange[1][0]>0;
 return {summary,marks,start,end,warm};`);
if(modeForSeries()){
 change("const result=await ev('('+live.toString()+')('+JSON.stringify(mode)+','+JSON.stringify(process.argv[3]||'跨武器切換')+')');",
 `const records=[];
  for(const preset of process.argv.slice(3)){
   const record=await ev('('+live.toString()+')("live",'+JSON.stringify(preset)+')');
   save('timing-'+records.length,record);
   console.log(preset,record.summary);
   records.push(record);
  }
  const result={summary:{pass:records.every(x=>x.summary.pass),tests:records.map(x=>x.summary)}};`);
}
function modeForSeries(){return process.argv[2]==='live'&&!pilot&&process.argv.length>4}
new Function('require','__dirname','process',code)(require,__dirname,process);
