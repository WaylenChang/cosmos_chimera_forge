const {setup,url}=require('../../export.cjs'),tab=require('../../cdp.cjs'),fs=require('fs');
tab(url,async({ev,wait})=>{
 await wait("['ready','paused'].includes(window.boot810?.phase)&&views[0]?.bones.size===276&&!!views[0].bendBands");
 await ev('('+setup.toString()+')()');
 const rows=await ev(`['chr_atk_melee_front','chr_atk_melee_sweep','chr_atk_melee_burst','chr_atk_dash'].map(id=>[id,bank.menu[id]?.stem,bank.has(id)?bank.take(id).props.map(o=>o.name):null])`);
 console.log(rows);
 fs.writeFileSync('../../../../../.local/rebuild40/SingleQ/other-ids.json',JSON.stringify(rows));
}).catch(e=>{console.error(e);process.exitCode=1});
