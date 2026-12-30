 const supportData=SUPPORT_DATA;
 function switchSupport(){
  if(!asset?.actualClips)return;
  const bank=supportData[asset.model?.userData?.rainProfile];
  if(!bank)return;
  const style=state.layer==='body'?'off':asset.outfit.get('footwear')||'original';
  for(const clip of asset.actualClips.values()){
   if(!bank[clip.name]||clip.supportStyle===style)continue;
   const changes=bank[clip.name][style];
   let count=0;
   for(const track of clip.tracks){
    const key=track.name.split('.')[0];
    if(!changes[key]||!track.name.endsWith('.quaternion'))continue;
    if(track.values.length!==changes[key].length)throw Error('Support grid mismatch');
    track.values.set(changes[key]);count++;
   }
   if(count!==6)throw Error('Missing support tracks '+count);
   clip.supportStyle=style;
  }
 }
