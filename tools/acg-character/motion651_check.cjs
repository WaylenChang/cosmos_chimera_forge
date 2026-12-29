const fs=require('fs'),path=require('path'), {pathToFileURL}=require('url'),assert=require('assert/strict');
async function main(){
 const root=path.resolve('Art/_incoming/motion438'),url=pathToFileURL(path.join(root,'progress.html')).href;
 const base='http://127.0.0.1:19383';
 const tab=await (await fetch(base+'/json/new?'+encodeURIComponent(url),{method:'PUT'})).json();
 const sock=new WebSocket(tab.webSocketDebuggerUrl);await new Promise(r=>sock.onopen=r);let id=0,wait=new Map(),errors=[];
 sock.onmessage=({data})=>{const q=JSON.parse(data);if(q.method==='Runtime.exceptionThrown')errors.push(q.params.exceptionDetails.exception?.description);if(q.id)wait.get(q.id)(q.result)};
 const send=(method,params={})=>new Promise(r=>{wait.set(++id,r);sock.send(JSON.stringify({id,method,params}))});
 const ev=async expression=>{const x=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(x.exceptionDetails)throw Error(x.exceptionDetails.exception.description);return x.result.value};
 const pause=ms=>new Promise(r=>setTimeout(r,ms));
 try{
 await send('Runtime.enable');await send('Page.enable');
 await send('Page.navigate',{url:url+'#id=chr_atk_sling_whirl'});await pause(900);
 assert.equal(await ev('$("heldList").children.length>=4&&$("heldLinks").querySelectorAll("span").length===2'),true);
 await ev('[...$("heldList").children].find(x=>x.innerText.includes("大鐮")).click()');
 assert.equal(await ev('$("heldLinks").querySelector("a").href.endsWith("gait=atk_scythe_reap")'),true);
 await ev("selected='chr_atk_scythe_reap';detail()");
 assert.equal(await ev("$('pic').firstChild.style.backgroundImage.includes('motion785/views/chr_atk_scythe_reap.jpg')"),true);
 await ev("selected='chr_atk_ranged_line';detail()");
 assert.equal(await ev("$('inspect').querySelector('h2').textContent"),'步槍直射');
 await ev("selected='chr_atk_sling_whirl';detail()");
 assert.equal(await ev("window.heldMap.size===48&&window.heldVersion===785&&$('top').querySelector('a[href$=\".glb\"]').href.includes('/motion786/')"),true);
 assert.equal(await ev("$('libraryCount').innerText.includes('218')&&$('heldCount').innerText.includes('48 / 48')"),true);
 assert.equal(await ev("Object.keys(window.heldEvidence).length===124&&$('sourceAudit').querySelectorAll('a').length===5"),true);
 await ev("[...$('heldList').children].find(x=>x.innerText.includes('單手劍下斬')).click()");
 assert.equal(await ev("$('heldLinks').querySelector('a').href.includes('19597/')&&$('heldLinks').querySelector('a').href.endsWith('gait=atk_sword_1h_front')"),true);
 await ev("selected='chr_atk_sword_1h_front';detail()");
 assert.equal(await ev("$('pic').firstChild.style.backgroundImage.includes('motion772/views/chr_atk_sword_1h_front.jpg')"),true);
 await ev("selected='chr_atk_sling_whirl';detail()");
 assert.equal(await ev("R.filter(r=>r.revision).length===48&&R.filter(r=>r.bare).length===94&&R.filter(r=>r.evidence==='same_side').length===58"),true);
 assert.equal(await ev("R.filter(r=>r.batch==='槍械擴充'&&r.proposal.cues.length===1).length"),5);
 for(const [word,clip] of [['火箭筒','rocket_launcher_2h'],['衝鋒槍','smg_2h'],['狙擊槍','sniper_2h'],['左輪手槍','revolver_1h'],['精確射手步槍','marksman_2h']]){
   const k='chr_atk_'+clip+'_line';
   assert.equal(await ev("$('reset').click();$('q').value='"+word+"';render();matches.some(r=>r.id==='"+k+"')"),true);
   assert.equal(await ev("selected='"+k+"';detail();$('inspect').innerText.includes('接入提案')&&$('inspect').querySelector('a[title*=試播]').href.endsWith('gait="+k.slice(4)+"')"),true)
 }
 await ev("$('reset').click();selected='chr_atk_sling_whirl';render()");
 await ev('checkRevision()');await pause(450);assert.equal(await ev('window.AGCrevision===D.revision'),true);
 assert.equal(await ev('R.filter(r=>r.extra).length'),27);
 assert.equal(await ev('R.filter(r=>r.priority).length'),await ev('D.version>=705?5:D.version===685?7:6'));
 assert.equal(await ev('R.every(r=>r.live.includes((18812+D.version)+"/")&&new URL(r.live).searchParams.get("gait")==r.id.slice(4))'),true);
 assert.equal(await ev('R.filter(r=>r.candidate===0).length'),94);
 assert.equal(await ev('R.every(r=>r.modes||r.batch!=="428")&&$("gameCount").textContent.includes(String(bound))'),true);
 assert.equal(await ev('$("gameNote").querySelector("a").href.endsWith("/game-adapter.json")'),true);
 console.log(errors);console.log(await ev('document.title+" "+document.querySelector("#count").innerText'));
 for(const width of [1400,390]){
 await send('Emulation.setDeviceMetricsOverride',{width,height:940,deviceScaleFactor:1,mobile:false});await pause(450);
 const stat=await ev('({width:document.documentElement.scrollWidth,rows:document.querySelectorAll("tr[data-id]").length,table:[$("list").clientWidth,$("list").scrollWidth],supp:R.filter(r=>r.extra).length,preview:document.querySelector("#pic div").style.backgroundImage})');
 console.log(stat);assert.equal(stat.rows,218);assert.ok(stat.width<=width && stat.width>=width-17);
 fs.writeFileSync(path.join(root,'check'+width+'.jpg'),Buffer.from((await send('Page.captureScreenshot',{format:'jpeg',quality:86})).data,'base64'));
 }
 for(const [cmd,n] of [['$("chainBtn").click()',42],['$("solveBtn").click()',24],['$("armBtn").click()',6],['$("contactBtn").click()',41],['$("filter").value="delta";render()',66],['$("filter").value="checked";render()',await ev('R.filter(r=>r.checked).length')],['$("filter").value="gap";render()',27],['$("filter").value="partial";render()',await ev('R.filter(r=>r.tier==="partial").length')],['$("filter").value="one_chain";render()',await ev('R.filter(r=>r.tier==="one_chain").length')],['$("filter").value="two_chains";render()',await ev('R.filter(r=>r.tier==="two_chains").length')],['$("contractBtn").click()',await ev('R.length-bound')],['$("filter").value="newID";render()',56],['$("filter").value="variant";render()',4],['$("axisBtn").click()',await ev('count(r=>r.axisReview)')],['$("priorityBtn").click()',await ev('count(r=>r.priority)')],['$("filter").value="fold";render()',5],['$("reset").click();$("batch").value="add";render()',60],['$("reset").click();document.querySelector("[data-tab=free]").click()',94],['document.querySelector("[data-tab=gear]").click()',124],['$("reset").click();$("q").value="chr_ledge_climb_up";render()',1],['$("q").value="__nada";render()',0],['$("reset").click()',218]])assert.equal(await ev(cmd+';matches.length'),n,cmd);
 console.log(await ev('$("next").click();$("angle").value="2";$("angle").onchange();[$("frame").innerText,$("angle").selectedOptions[0].textContent,$("inspect").querySelector("a[title*=試播]").href]'));
 await ev('document.querySelector("#rows tr[data-id=chr_ledge_climb_up] a").click();$("angle").value="-2";$("angle").onchange()');await pause(100);
 assert.equal(await ev('selected==="chr_ledge_climb_up"&&$("pic").childElementCount===2&&!$("pic").children[1].hidden'),true);
 await ev('location.reload()');await pause(750);assert.equal(await ev('selected'),"chr_ledge_climb_up");
 assert.equal(await ev('$("inspect").innerText.includes("接入提案")&&$("inspect").innerText.includes("場景支撐")'),true);
 assert.equal(await ev('R.filter(r=>r.axisReview&&r.bare).length'),0);
 if(await ev("D.version===723")){
   assert.equal(await ev("count(r=>r.axisReview)"),0);
   assert.equal(await ev('$("trialStatus").textContent.includes("31 / 31")'),true);
 }
 assert.deepEqual(errors,[]);await send('Emulation.clearDeviceMetricsOverride');console.log('ok')
 }finally{sock.close();await fetch(base+'/json/close/'+tab.id)}
}
main().catch(e=>{console.error(e.message);process.exitCode=1})
