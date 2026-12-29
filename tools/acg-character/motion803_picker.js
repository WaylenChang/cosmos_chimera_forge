// Keep one clip selector. Alternate lengths live in the GLB, while the panel
// shows the player's chosen move independently of the equipped head.
const weapon803=document.createElement('select');
weapon803.id='combat803-weapon';
weapon803.style.cssText=action794.style.cssText;
weapon803.setAttribute('aria-label','武器類型');
const types803=WEAPONS803;
for(const [family,name] of Object.entries({unarmed:'徒手',heavy:'雙手武器',dual:'雙持',shield:'單手與盾',mobile:'射擊及投擲'})){
  const group=document.createElement('optgroup');
  group.label=name;
  for(const [stem,row] of Object.entries(types803)){
    if(row.family===family)group.append(new Option(row.label,stem));
  }
  weapon803.append(group);
}
function variant803(key){
  const row=combat794[key];
  if(!row)return key;
  const base=row.baseClip||key;
  const pair=[left794.value,right794.value];
  let candidates=[];
  if(row.family==='dual'){
    if(pair.every(h=>h==='dagger'))candidates.push('dagger');
    if(pair.every(h=>['twin','dagger','wand'].includes(h)))candidates.push('short');
    else if(pair.every(h=>['twin','dagger','wand','hammer'].includes(h)))candidates.push('medium');
  }else if([548,560,587].includes(row.camera)){
    const head=main794.value;
    if(['wand','hammer'].includes(head))candidates.push(head);
    if(['wand','dagger'].includes(head))candidates.push('short');
    if(['hammer','axe'].includes(head))candidates.push('medium');
  }
  return candidates.map(v=>base+'_'+v).find(k=>combat794[k])||base;
}
const categories803={adv:'移動與閃避',def:'防禦',hit:'受擊',atk:'攻擊'};
for(const [prefix,title] of Object.entries(categories803)){
  const group=document.createElement('optgroup');
  group.label=title;
  for(const [key,row] of Object.entries(combat794)){
    if(row.baseClip||!key.startsWith('chr_'+prefix+'_'))continue;
    const option=new Option(row.label,key);
    option.dataset.stem=row.stem;
    group.append(option);
  }
  action794.append(group);
}
function filter803(stem){
  if(action794.dataset.stem===stem)return;
  weapon803.value=stem;action794.dataset.stem=stem;
  for(const group of action794.children){
    if(group.tagName!=='OPTGROUP')continue;
    let count=0;
    for(const option of group.children){
      option.hidden=option.dataset.stem!==stem;
      if(!option.hidden)count++;
    }
    group.hidden=!count;
  }
}
weapon803.onchange=()=>{
  const stem=weapon803.value,prev=action794.value;
  const same=prev?.replace('_'+action794.dataset.stem+'_','_'+stem+'_');
  filter803(stem);
  action794.value=combat794[same]?.stem===stem?same:'chr_adv_'+stem+'_walk';
  action794.onchange();
};
filter803(weapon803.value);
