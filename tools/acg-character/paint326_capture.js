// Inserted into the verified room runner by paint326.py. These are asynchronous views.
async function reviewPaint326() {
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
const observations = [];
async function inspect(style, pack, clip) {
  const row = await ev(`(() => {
    const view = views[0], names = [], sleeves = [];
    view.clone.traverseVisible(m => {
      if (!m.isMesh || !m.material.map) return;
      const part = (m.userData.name || m.name).split('.')[0];
      names.push(part);
      if (part !== 'Draped silk') return;
      const {position, uv} = m.geometry.attributes;
      if (uv?.count !== 4674 || !position.array.every(Number.isFinite)) throw Error('Invalid sleeve');
      sleeves.push(m.material.map.uuid);
    });
    return {clip:view.clip?.name, outfit:Object.fromEntries(asset.outfit), names, sleeves};
  })()`);
  if (row.clip !== clip || row.outfit.pack !== pack || row.outfit.middle !== style ||
      row.sleeves.length !== 4 || row.names.includes('Indigo patch') !== (pack !== 'off'))
    throw Error('Unexpected mount '+JSON.stringify(row));
  if (observations.length && (row.sleeves[0] === observations[0].sleeves[0]) !== (style === 'original'))
    throw Error('Sleeve texture did not switch or restore');
  observations.push(row);
  fs.writeFileSync(process.env.OUT+'/observations.json', JSON.stringify(observations,null,2));
}
async function shot(name,x,y,h,az){
 const data=await ev(`(()=>{const v=views[0],cam=new THREE.OrthographicCamera(-${h/2},${h/2},${h/2},-${h/2},.01,20);
 cam.position.set(${x+4*Math.sin(az)},${y},${4*Math.cos(az)});cam.lookAt(${x},${y},0);cam.updateMatrixWorld();
 renderer.setSize(900,900,false);renderer.setScissorTest(false);renderer.setViewport(0,0,900,900);renderer.clear();renderer.render(v.scene,cam);return renderer.domElement.toDataURL('image/png')})()`);
 fs.writeFileSync(process.env.OUT+'/'+name+'.png',Buffer.from(data.split(',')[1],'base64'))
}

async function outfit(style) {
  await ev("for(const k of ['middle','bottoms','hat','pack','footwear','hands'])asset.outfit.set(k,'"+style+"');applyVisibility();true");
  await wait(800);
}
await wait(700);
await inspect('original','original','chr_walk');
await shot('front',0,.88,1.87,0);
await shot('side',0,1.18,.77,1.57);
await shot('rear',0,1.13,1.22,Math.PI);
await shot('face',0,1.5,.54,0);
await ev("selectMotion([...asset.actualClips].find(([,v])=>v.name==='chr_mine_pick')[0]);true");
await wait(1400);
await inspect('original','original','chr_mine_pick');
await shot('mine',0,1.1,1.3,.92);
await shot('mineLeft',0,1.1,1.3,-.92);
await outfit('alternate');
await inspect('alternate','alternate','chr_mine_pick');
await shot('alt',0,1.13,1.22,-1.45);
await ev("asset.outfit.set('pack','off');applyVisibility();true");
await wait(450);
await inspect('alternate','off','chr_mine_pick');
await shot('off',0,1.15,1.1,0);
await outfit('original');
await inspect('original','original','chr_mine_pick');
await shot('remount',0,1.15,1.1,0);
}
