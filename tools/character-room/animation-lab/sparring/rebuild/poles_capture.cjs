// Export each public take from the pinned 828C mounted player, in a temporary lab tab.
const {setup,url,base}=require('../export.cjs');
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto'),zlib=require('node:zlib');
const withTab=require('../cdp.cjs');
const dir='.local/rebuild40/poles/';
const catalog=JSON.parse(fs.readFileSync('Art/_incoming/motion828/828c/check-1798440722676/catalog.json'));
const {pins,actors}=JSON.parse(fs.readFileSync('.local/sparring-0101/index.json'));
const stems=['axe_hammer_2h','axe_2h','spear_2h','banner_2h','staff_2h','scythe'];
assert.deepEqual(actors.slice(1,7).map(a=>a.stem),stems);
async function capture(){
 fs.mkdirSync(dir,{recursive:true});
 for(const [name,hash] of Object.entries(pins)){
  const response=await fetch(base+name);assert(response.ok);
  const h=crypto.createHash('sha256');
  for await(const chunk of response.body)h.update(chunk);
  assert.equal(h.digest('hex'),hash);
 }
 await withTab(url,async({ev,wait})=>{
  await wait("['ready','paused'].includes(window.boot810?.phase)&&views[0]?.bones.size===276&&!!views[0].bendBands");
  const info=await ev('('+setup.toString()+')()');
  assert.deepEqual(info.actors,actors.map(({digest,...a})=>a));
  for(const stem of stems){
   const select=ids=>ids.filter(k=>k.includes('_'+stem+'_')).sort();
   const ids=select(catalog.actions);
   assert.deepEqual(ids,select(catalog.combo));
   const aliases=await ev('Object.keys(bank.menu).filter(id=>bank.menu[id].stem==='+JSON.stringify(stem)+')'); for(const id of aliases)if(!ids.includes(id)&&catalog.actions.includes(id)){console.log('Additional',id);ids.push(id)}; const extra=await ev(JSON.stringify(ids)+'.map(id=>[id,bank.has(id),bank.menu[id]])');
   const out={pins,stem,extra,clips:{}};
   for(const [id,present,entry] of extra){
    assert(present,id);if(entry?.stem!==stem)console.log('Mapping',id,entry?.stem);
    const c=await ev('bank.take('+JSON.stringify(id)+')');
    assert.equal(Buffer.from(c.poses,'base64').length,c.frames*(53*7+c.props.length*8)*4);
    out.clips[id]=c;
   }
   out.geos=await ev("bank.geos");
   console.log(stem,ids.length,Object.keys(out.geos));
   fs.writeFileSync(dir+stem+'.json.gz',zlib.gzipSync(JSON.stringify(out)));
  }
 });
}
capture().catch(e=>{console.error(e);process.exitCode=1});


