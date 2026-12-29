// Exercise the generated filter and length resolver without starting another browser.
const fs=require('node:fs'), path=require('node:path'), vm=require('node:vm');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../Art/_incoming');
const suffix=process.env.AMEMORI807_B==='1'?'b':'';
const room=path.join(root,'astraArt18/fitting/motion807'+suffix);
const out=path.join(root,'motion797/room807'+suffix);
const js=fs.readFileSync(path.join(room,'studio.js'),'utf8');
const {actions,types}=JSON.parse(fs.readFileSync(path.join(out,'menu.json'),'utf8'));
const start=js.indexOf('const weapon803=');
const end=js.indexOf('window.armed803=',start);
assert(start>0&&end>start);
class Element {
  constructor(tagName){
    this.tagName=tagName.toUpperCase();
    this.children=[];
    this.style={};
    this.dataset={};
  }
  setAttribute(){}
  append(node){this.children.push(node)}
  get options(){return this.children.flatMap(g=>g.children)}
  get value(){return this.selected??this.options[0]?.value??''}
  set value(v){this.selected=v}
}
const action794=new Element('select');
const right794={},left794={},main794={};
const ctx={document:{createElement:t=>new Element(t)},action794,combat794:actions,
  Option:class{constructor(label,value){Object.assign(this,{label,value,dataset:{}})}},
  right794,left794,main794};
const bridge=vm.runInNewContext(js.slice(start,end)+';({variant803,filter803,weapon803})',ctx,{timeout:1000});
const {variant803,filter803,weapon803}=bridge;
assert.equal(weapon803.options.length,40);
assert.equal(action794.children.length,4);
const entries=Object.keys(actions).filter(k=>!actions[k].baseClip);
assert.deepEqual(action794.options.map(o=>o.value).sort(),entries.sort());
const rows=[];
for(const stem of Object.keys(types)){
  filter803(stem);
  assert.equal(weapon803.value,stem);
  const shown=action794.options.filter(o=>!o.hidden).map(o=>o.value).sort();
  assert.deepEqual(shown,entries.filter(k=>actions[k].stem===stem));
  for(const [type,act] of [['adv','walk'],['adv','run'],['def','guard'],['def','block'],['hit','front'],['hit','side'],['def','parry']]){
    assert(shown.includes('chr_'+type+'_'+stem+'_'+act));
  }
  rows.push({stem,options:shown.length});
}
const result={families:rows,options:entries.length,heads:[]};
const pairs=['twin','dagger','wand','hammer','axe','sword','mace'];
for(const l of pairs)for(const r of pairs){
  left794.value=l;right794.value=r;
  const rank=Math.max(pairs.indexOf(l),pairs.indexOf(r));
  const base='chr_atk_dual_jump';
  const suffix=l==='dagger'&&r==='dagger'?'_dagger':rank<3?'_short':rank===3?'_medium':'';
  assert.equal(variant803(base),base+suffix);
  for(const side of ['walk','run']){
    const gait='chr_adv_dual_'+side;
    assert.equal(variant803(gait),gait+(rank<3&&!(suffix&&side==='run'&&[l,r].includes('wand'))?'_short':''));
  }
  result.heads.push([l,r,variant803(base)]);
}
for(const base of ['chr_atk_sword_1h_jump','chr_atk_sword_shield_guard_jump']){
  for(const [key,suffix] of Object.entries({sword:'',hammer:'_hammer',axe:'_medium',wand:'_wand',dagger:'_short'})){
    main794.value=key;
    assert.equal(variant803(base),base+suffix);
    result.heads.push([base,key,variant803(base)]);
  }
}
if(suffix){
  for(const stem of ['sword_1h','sword_shield_guard']){
    const run='chr_adv_'+stem+'_run',dash='chr_atk_'+stem+'_dash';
    main794.value='wand';
    assert.equal(variant803(run),run);
    assert.equal(variant803(dash),dash);
    main794.value='dagger';
    assert.equal(variant803(run),run+'_short');
    assert.equal(variant803(dash),dash+'_short');
  }
}
fs.writeFileSync(path.join(out,'filter-check.json'),JSON.stringify(result,null,1));
console.log('Checked',rows.length,'weapon choices,',entries.length,'actions,',result.heads.length,'loadouts');
