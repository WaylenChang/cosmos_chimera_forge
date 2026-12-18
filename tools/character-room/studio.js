"use strict";
(()=>{
 const panel=document.createElement('div');
 panel.style.cssText='display:grid;gap:5px;padding:6px';
 const values=new Map();
 const controls=[];
 const render=()=>{
  const settings=values.get(currentKey)||[0,0,0];
  for(const view of views)for(const {mesh} of view.meshes||[]){
   for(const [i,{key}] of controls.entries()){
    const index=mesh.morphTargetDictionary?.[key];
    if(index!==undefined)mesh.morphTargetInfluences[index]=settings[i]/100;
   }
  }
 };
 for(const [key,title] of [['JawWidth','下顎寬度'],['EyeSpacing','眼距'],['EyeHeight','眼型高度']]){
  const label=document.createElement('label');
  const input=document.createElement('input');
  input.type='range';input.min=-100;input.max=100;input.value=0;
  input.style.cssText='width:56%;vertical-align:middle';
  input.id='studio'+key;
  label.append(title+' ',input);
  input.oninput=()=>{values.set(currentKey,controls.map(c=>Number(c.input.value)));render()};
  controls.push({key,input});
  panel.append(label);
 }
 const reset=document.createElement('button');
 reset.textContent='還原臉型';
 reset.style.cssText='width:100%;height:auto;padding:5px';
 const heading=document.createElement('strong');
 heading.textContent='捏臉 · 試作';
 const source=document.createElement('small');
 source.style.color='#acd5d7';
 panel.prepend(source,heading);
 reset.onclick=()=>{values.delete(currentKey);sync()};
 panel.append(reset);
 function sync(){
  panel.hidden=!asset||!currentKey?.endsWith(':astra_fit');
  panel.style.display=panel.hidden?'none':'grid';
  if(panel.hidden)return;
  controls.forEach(({input},i)=>input.value=values.get(currentKey)?.[i]||0);
  render();
 }
 const update=updateControls;
 updateControls=function(...args){update(...args);sync()};
 document.addEventListener('DOMContentLoaded',()=>{
  $('details39').prepend(panel);sync();
  const fit=window.fitFrame;
  window.fitFrame=(view,time)=>{
   fit(view,time);
   const meta=asset?.model?.userData;
   if(view===views[0]&&meta?.rainProfile){
    const id=view.clip?.name;
    const label=!id?'靜態':meta.maleClips.includes(id)?'男性動捕重映射':'雨森原動作';
    const text='雨森骨架 · '+label;
    if(source.textContent!==text)source.textContent=text;
   }
   const panels=view.studioSleeves??=view.meshes.filter(({mesh})=>mesh.userData.drapeSide);
   if(!panels.length)return;
   const skin=panels[0].mesh.skeleton;
   for(const side of ['L','R']){
    const i=skin.bones.findIndex(b=>b.name===(side==='L'?'LeftUpperArm':'RightUpperArm'));
    if(i<0)continue;
    const basis=new THREE.Matrix4().multiplyMatrices(skin.bones[i].matrixWorld,skin.boneInverses[i]);
    const sign=side==='L'?1:-1;
    const drop=Math.max(0,-sign*basis.elements[1]);
    const dir=new THREE.Vector3(sign*.16*drop,-1,-.38*drop).transformDirection(basis.invert());
    for(const {mesh} of panels)if(mesh.userData.drapeSide===side){
     const w=mesh.morphTargetInfluences;
     w[0]=dir.x;w[1]=1+dir.y;w[2]=dir.z;
    }
   }
  };
  character.addEventListener('change',()=>{
   const mode=currentKey?.split(':').pop();
   if(!['astra_fit','astra_art'].includes(mode))return;
   const key='local:'+character.value+':'+mode;
   if(options.has(key))requestedVersion=key;
  },true);
  const prev=updateVersions;
  updateVersions=()=>{
   prev();
   for(const o of $('version').options){
    if(o.value.endsWith(':astra_fit'))o.textContent='Astra · 試裝實驗';
    if(o.value.endsWith(':astra_art'))o.textContent='Astra · 靜態原作';
   }
  };
 });
})();
