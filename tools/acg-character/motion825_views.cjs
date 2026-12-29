// Use the already mounted viewer and the same single Chrome process as 824G.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const tag = process.argv[2], mode = process.argv[3];
let source = fs.readFileSync(path.join(__dirname,'motion812_check.cjs'),'utf8')
 .replace('811|812[a-z]?','824g|825[a-f]')
 .replace("home,'motion812',tag","home,'motion825',tag");
function take(id,ticks,yaw,video,tag){
 const p=playback96;
 p.stop();cancelAnimationFrame(frame);
 $('roomTab0').click();
 const btn=document.querySelector('[data-clip="'+id+'"]');
 if(!btn||btn.disabled)throw Error('Unavailable '+id);
 btn.click();
 const v=views[0],rows=[],shots=[];
 let now=performance.now(),start;
 const end=Math.max(...ticks);
 const overlay=document.createElement('canvas');
 overlay.width=1280;overlay.height=800;
 const ctx=overlay.getContext('2d');
 const grid=new THREE.GridHelper(12,24,0x829493,0xa4b4b6);
 grid.material.transparent=true;
 grid.material.opacity=.32;
 const tip=id.includes('sword')?[0,1.496625,0]:id.includes('spear')?[0,1.561564,0]:[.114975,.574264,.261619];
 const trace=[];
 const label=id.includes('sword')?'大劍':id.includes('spear')?'長槍':'重錘';
 const reverse=id.endsWith('_r');
 const ink=reverse?'#aa4928':'#07625e';
 const dims=renderer.getSize(new THREE.Vector2());
 const clipRect=renderer.getScissor(new THREE.Vector4());
 const clipOn=renderer.getScissorTest();
 const port=renderer.getViewport(new THREE.Vector4());
 const shade=document.createElement('canvas');
 shade.width=shade.height=128;
 const brush=shade.getContext('2d'),rad=brush.createRadialGradient(64,64,0,64,64,64);
 rad.addColorStop(0,'rgba(30,43,62,0.35)');
 rad.addColorStop(1,'rgba(30,43,62,0)');
 brush.fillStyle=rad;brush.fillRect(0,0,128,128);
 const shadow=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(shade),transparent:true,depthWrite:false}));
 shadow.rotation.x=-Math.PI/2;
 shadow.scale.set(1.24,.88,1);
 for(let i=0;i<=end+160;i++){
   p.pump(now);p.render();updatePlayback();now+=1000/30;
   if(views[0]!==v||!renderer.info.render.triangles)throw Error('Missing actor');
   const tick=Math.round(v.mixer.existingAction(v.clip).time*30);
   const lanes=Object.values(live415);
   start??=lanes.map(w=>w.done);
   if(lanes.some((w,j)=>w.errors||w.done!==start[j]+i))throw Error('Worker step '+i);
   if(v.clip.name!==id||v.sequenceMix||v.exchange805?.kind)continue;
   const local=n=>v.clone.worldToLocal(v.bones.get(n).getWorldPosition(new THREE.Vector3()));
   const prop=v.studioProp;
   if(!prop?.visible||prop.parent!==v.clone)throw Error('Weapon detached '+id);
   const hands=['Left','Right'].map(s=>['UpperArm','LowerArm','Hand'].map(n=>local(s+n).toArray()));
   rows.push({tick,arms:hands,prop:[...prop.position.toArray(),...prop.quaternion.toArray()]});
   if(ticks.includes(tick)){
     const camera=v.camera.clone(),angle=yaw*Math.PI/180;
     if(video){
       renderer.setSize(1280,800,false);renderer.setScissorTest(false);renderer.setViewport(0,0,1280,800);
       camera.aspect=1.6;
       camera.fov=23;
       camera.updateProjectionMatrix();
     }
     const target=local('Hips');
     target.y=video ? .97 : .92;
     if(!id.includes('_jump_')&&!id.includes('_roll_')&&!id.endsWith('dash')){
        target.x=0;target.z=.22;
     }
     const center=v.clone.localToWorld(target.clone());
     const scale=v.clone.getWorldScale(new THREE.Vector3()).y;
     const wide=/sword|spear|banner/.test(id);
     const radius=scale*(video?(wide?2.43:2.02):(wide?2.22:1.83))/Math.tan(camera.fov*Math.PI/360)/camera.aspect;
     const pitch=.20;
     camera.position.copy(center).addScaledVector(new THREE.Vector3(Math.sin(angle)*Math.cos(pitch),Math.sin(pitch),Math.cos(angle)*Math.cos(pitch)),radius);
     camera.lookAt(center);camera.updateMatrixWorld(true);
     const bg=v.scene.background;
     if(video){
        v.scene.background=new THREE.Color(0xeaf0ef);
        const feet=local('LeftFoot').lerp(local('RightFoot'),.5);
        shadow.position.set(feet.x,.001,feet.z);
        v.clone.add(grid,shadow);
     }
     renderer.clear();renderer.render(v.scene,camera);
     if(video){
        ctx.fillStyle='#eaf0ef';ctx.fillRect(0,0,1280,800);ctx.drawImage(renderer.domElement,0,0,1280,800);
        const pt=prop.localToWorld(new THREE.Vector3(...tip)).project(camera);
        trace.push([640*(1+pt.x),400*(1-pt.y)]);
        if(tick>=30&&tick<54){
           for(let j=1;j<=Math.min(10,trace.length-1);j++){
             ctx.beginPath();ctx.moveTo(...trace.at(-j));ctx.lineTo(...trace.at(-j-1));
             ctx.strokeStyle=ink;ctx.globalAlpha=(11-j)*.077;ctx.lineWidth=3;ctx.stroke();
           }
        }
        ctx.globalAlpha=1;
        ctx.fillStyle=ink;ctx.fillRect(46,40,6,62);
        ctx.font='600 30px "Microsoft JhengHei"';ctx.fillText(label+'　'+(reverse?'反向橫掃':'橫掃'),70,68);
        ctx.font='bold 16px Arial';ctx.fillText('AMEMORI    /    '+tag.toUpperCase()+'     /     1×',71,98);
        ctx.font='600 25px "Microsoft JhengHei"';ctx.textAlign='right';
        ctx.fillText(tick<27?'蓄力':tick<35?'轉身加速':tick<43?'下斜揮擊':tick<45?'觸地':tick<54?'提起':'收勢',1228,72);
        ctx.textAlign='left';ctx.fillStyle='#c1cecc';ctx.fillRect(46,752,1188,4);
        ctx.fillStyle=ink;ctx.fillRect(46,752,1188*(tick-10)/53,4);
        for(const t of [35,43])ctx.fillRect(46+1188*(t-10)/53,746,3,16);
        v.clone.remove(grid,shadow);v.scene.background=bg;
        renderer.setSize(dims.x,dims.y,false);renderer.setViewport(port);renderer.setScissor(clipRect);renderer.setScissorTest(clipOn);
     }
     shots.push({tick,yaw,url:(video?overlay:renderer.domElement).toDataURL('image/jpeg',.95).split(',')[1]});
   }
   if(tick>=end)break;
 }
 grid.geometry.dispose();grid.material.dispose();shadow.geometry.dispose();shadow.material.map.dispose();shadow.material.dispose();
 return {rows,shots};
}
async function probe({ev,out,save}){
 const video=mode==='--film';
 assert(!video||tag.startsWith('825'));
 const tests=video?[
  ['sword_2h_sweep',-18],['sword_2h_sweep_r',23],
  ['axe_hammer_2h_sweep_l',-28],['axe_hammer_2h_sweep_r',26],
  ['spear_2h_sweep_l',-18],['spear_2h_sweep_r',25],
 ]:[
  ['sword_2h_sweep',0,35],['sword_2h_sweep_r',24,35],['axe_hammer_2h_sweep_l',-30,35],
  ['axe_2h_roll_left',-26,52],['staff_2h_jump_right',30,36],['spear_2h_sweep_r',18,35],
  ['banner_2h_dash',-20,32],['scythe_jump_right',17,36]
 ];
 let count=0;
 for(const [stem,yaw,hit] of tests){
    const id='chr_atk_'+stem;
    const ticks=video?Array.from({length:54},(_,i)=>i+10):[hit-6,hit,hit+4,hit+(stem.includes('jump')?9:8),hit+15];
    const {rows,shots}=await ev('('+take.toString()+')(...'+JSON.stringify([id,ticks,yaw,video,tag])+')');
    save(id,rows);
    assert.deepEqual(shots.map(s=>s.tick),ticks,id);
    console.log(id,rows.length,shots.length);
    for(const s of shots){
       const file=video?String(count++).padStart(4,'0'):stem+'-'+s.tick;
       fs.writeFileSync(path.join(out,file+'.jpg'),Buffer.from(s.url,'base64'));
    }
 }
}
if(['--film','--views'].includes(mode)){
 process.argv[3]='';
 source=source.replace('  if(preset)await ev','  return await probe({ev,out,save});\n  if(preset)await ev');
}
new Function('require','__dirname','probe',source)(require,__dirname,probe);
