const studyF=process.argv.includes('--study-f');
// Capture real moving states from the equipped player at native key times.
const withTab=require('../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const out='.local/rebuild40/poles/'+(studyF?'F':'E')+'/',base='http://127.0.0.1:19831/';
async function main(){
 const rows=[];
 for(const [stem,role,frames] of [['scythe','atk_roll_right',[52,72,105,124,171,208]],['banner_2h','atk_roll_backward',[53,60,83,120]],['staff_2h','atk_roll_right',[121,124,125,132,208]],['spear_2h','atk_jump',[96,141,172,191]]]){
  await withTab(base+'compare?weapon='+stem+'&view='+(studyF?'craftF':'craft')+'&role='+role+'&frame=0&rate=0.5',async({ev,wait,send})=>{
   await wait('window.compare?.ready',25000);
   for(const frame of frames){
    const actual=await ev("(()=>{zoom=.78;const c=S.views[1].c;S.seek(cursorAt(c,"+frame+"/120));draw();return [S.views[1].row.revision,S.views[1].c.route,S.cursor*S.duration*120]})()");
    assert.equal(actual[0],studyF?18:16);assert.equal(actual[1],role);assert(Math.abs(actual[2]-frame)<.01);
    const img=await send('Page.captureScreenshot',{format:'jpeg',quality:85});
    fs.writeFileSync(out+'arc-'+stem+'-'+frame+'.jpg',Buffer.from(img.data,'base64'));
    rows.push({stem,role,frame,actual});
   }
  },[1060,590]);
 }
 fs.writeFileSync(out+'focus.json',JSON.stringify(rows,null,2));console.log(rows.length,'native keys checked');
}
main().catch(e=>{console.error(e);process.exitCode=1});

