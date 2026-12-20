// Only the controlled fitting clip uses the two baked grids. Keep normal
// room motions and the source animation catalog independent of this study.
const sleeveCycle47=(()=>{
 const name='chr_sleeve_cycle',id='clip:study:'+name,label='T-pose ↔ 待機 · 袖擺';
 const frames=186,rate=30,span=2337*3;
 const action='sleeveCycle47';
 icons.sleevePose='M12 2a2.2 2.2 0 1 0 0 4.4A2.2 2.2 0 1 0 12 2 M2 9h20 M12 9v7 M12 16l-3 6 M12 16l3 6 M4 9v5l3-1V9 M20 9v5l-3-1V9';
 iconButton('motions',action,label,'sleevePose',play,false);
 const button=buttons[action];
 button.id=action;
 button.hidden=true;
 const url=new URLSearchParams(location.search);
 let requested=url.get('pose')==='sleeve',loading,clip;
 const data={};
 const ease=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
 function makeClip(bones){
  const times=Array.from({length:frames+1},(_,i)=>i/rate);
  const blend=times.map((_,i)=>ease((i-18)/60)-ease((i-108)/60));
  const tracks=[];
  for(const [bone,a,b] of bones)for(const [attr,start,end] of [['position',0,3],['quaternion',3,7],['scale',7,10]]){
   const rot=start===3,Type=rot?THREE.Quaternion:THREE.Vector3;
   const from=new Type().fromArray(a,start),to=new Type().fromArray(b,start);
   const values=[];
   for(const t of blend){
    const v=from.clone();
    if(rot)v.slerp(to,t);else v.lerp(to,t);
    values.push(...v.toArray());
   }
   tracks.push(new (rot?THREE.QuaternionKeyframeTrack:THREE.VectorKeyframeTrack)(bone+'.'+attr,times,values));
  }
  return new THREE.AnimationClip(name,frames/rate,tracks);
 }
 async function get(path){
  const response=await fetch('/'+path,{cache:'no-store'});
  if(!response.ok)throw Error(path+' '+response.status);
  return response;
 }
 async function load(){
  const styles=['original','alternate'];
  const [meta,...buffers]=await Promise.all([get('original.json').then(r=>r.json()),
   ...styles.map(style=>get(style+'.bin').then(r=>r.arrayBuffer()))]);
  for(const [index,style] of styles.entries()){
   const grid=new Float32Array(buffers[index]);
   if(grid.length!==span*4*frames)throw Error('Incomplete '+style+' sleeve cycle');
   data[style]=grid;
  }
  if(meta.bones.length!==276)throw Error('Incomplete fitting rig');
  clip=makeClip(meta.bones);
 }
 function apply(view,q,side,f){
  const grid=data[asset.outfit.get('middle')==='alternate'?'alternate':'original'];
  const time=view.mixer.existingAction(view.clip).time*rate;
  const frame=Math.min(frames-1,Math.floor(time)),u=time-frame;
  const offset=(frame*4+(side==='Right'?0:2)+f)*span;
  const next=(offset+4*span)%grid.length;
  const before=(offset+grid.length-4*span)%grid.length,after=(next+4*span)%grid.length;
  const dst=q.geo.attributes.position.array,src=q.source.attributes.position.array;
  for(let k=0;k<span;k++){
   // Cubic interpolation avoids cutting across a moving crease at half frames.
   const a=grid[before+k],b=grid[offset+k],c=grid[next+k],d=grid[after+k];
   dst[k]=b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)));
   dst[k+span]=dst[k]+.05*(src[k+span]-src[k]);
  }
 }
 function play(){
  if(!asset?.actualClips.has(id))return;
  selectMotion(id);
  const view=views[0];
  view.transition=null;view.leadIn=0;
  $('again').click();
 }

 function sync(){
  const enabled=currentKey?.endsWith('chr_protagonist_amemori_sumiha:astra_fit')&&asset?.model.userData.rainProfile==='amemori_sumiha';
  button.hidden=!enabled;
  button.style.display=enabled?'':'none';
  if(!enabled||!asset)return;

  if(!clip){
   setButton(action,label,false,'載入中');
   loading??=load().then(sync).catch(e=>{setButton(action,label,false,'載入失敗，請重新整理');console.error(e)});
   return;
  }
  if(!asset.actualClips.has(id)){
   asset.actualClips.set(id,clip);
   asset.cycles?.add(name);
   motionTranslations.set(name,label);
  }
  setButton(action,label,state.motion===id);
  if(requested){
   requested=false;
   asset.outfit.set('pack','off');
   state.orbit=false;
   asset.outfit.set('middle','original');
   $('wardrobeSlot').onchange();
   selectLayer('dressed');applyVisibility();
   play();
   yaw=0;pitch=0;zoom=1.04;
  }
 }
 document.addEventListener('DOMContentLoaded',()=>{

  new MutationObserver(sync).observe($('clipSelect'),{childList:true,subtree:true});
  sync();
 });
 return {apply,name,sync};
})();
