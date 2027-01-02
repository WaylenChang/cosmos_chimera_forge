// Read the same mounted player and all public greatsword IDs, including the legacy slots.
const {setup,url,base}=require('../export.cjs');
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto'),zlib=require('node:zlib');
const withTab=require('../cdp.cjs');
const dir='.local/rebuild40/greatsword/';
const catalog=JSON.parse(fs.readFileSync('Art/_incoming/motion828/828c/check-1798440722676/catalog.json'));
const pins=JSON.parse(fs.readFileSync('.local/sparring-0101/index.json')).pins;
const select=ids=>ids.filter(k=>k.includes('_sword_2h_')).sort();
const ids=select(catalog.actions);
assert.deepEqual(ids,select(catalog.combo));assert.equal(ids.length,40);
async function capture(){
 for(const [name,hash] of Object.entries(pins)){
  const response=await fetch(base+name);assert(response.ok);
  const h=crypto.createHash('sha256');
  for await(const chunk of response.body)h.update(chunk);
  console.log(name,h.copy().digest('hex'));assert.equal(h.digest('hex'),hash);
 }
 await withTab(url,async({ev,wait})=>{
  await wait("['ready','paused'].includes(window.boot810?.phase)&&views[0]?.bones.size===276&&!!views[0].bendBands");
  const info=await ev('('+setup.toString()+')()');
  const extra=await ev(JSON.stringify(ids)+'.map(id=>[id,bank.has(id),bank.menu[id]])');
  fs.writeFileSync(dir+'routes6.json',JSON.stringify(extra,null,2));
  const out={pins,clips:{}};
  for(const [id,present,entry] of extra){
   if(!present){console.log('RESOLVE',id,entry);continue}
   const c=await ev('bank.take('+JSON.stringify(id)+')');
   assert.equal(Buffer.from(c.poses,'base64').length,c.frames*(53*7+c.props.length*8)*4);
   out.clips[id]=c;console.log(id,c.frames,c.props.length);
  }
  fs.writeFileSync(dir+'armed6.json.gz',zlib.gzipSync(JSON.stringify(out)));
 });
}
capture().catch(e=>{console.error(e);process.exitCode=1});

