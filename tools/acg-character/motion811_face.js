// Use the donor's own triangles for cheek colour and the inner mouth. The
// copied patch shares the head weights and the three live fitting morphs.
function faceSurface(v){
 const skin=v.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 const g=skin.geometry, p=g.attributes.position, indices=[], source=[], remap=new Map();
 for(let i=0;i<g.index.count;i+=3){
  const a=g.index.getX(i);
  if(p.getY(a)<1.411||p.getY(a)>1.583||p.getZ(a)<.028)continue;
  for(let j=i;j<i+3;j++){
   const n=g.index.getX(j);
   if(!remap.has(n)){remap.set(n,source.length);source.push(n)}
   indices.push(remap.get(n));
  }
 }
 if(!indices.length)throw Error('Missing cheek surface');
 const copy=a=>{
  const dst=new a.array.constructor(a.itemSize*source.length);
  source.forEach((n,i)=>dst.set(a.array.subarray(n*a.itemSize,(n+1)*a.itemSize),i*a.itemSize));
  return new THREE.BufferAttribute(dst,a.itemSize,a.normalized);
 };
 const patch=new THREE.BufferGeometry();
 for(const k of ['position','normal','skinIndex','skinWeight'])patch.setAttribute(k,copy(g.attributes[k]));
 patch.setIndex(indices);
 patch.morphAttributes.position=g.morphAttributes.position.map(copy);
 patch.morphTargetsRelative=true;
 patch.setAttribute('uv',new THREE.Float32BufferAttribute(source.flatMap(i=>[(p.getX(i)+.1)/.2,(p.getY(i)-1.42)/.15]),2));
 const canvas=document.createElement('canvas');
 canvas.width=512;canvas.height=384;
 const map=new THREE.CanvasTexture(canvas);
 map.encoding=THREE.sRGBEncoding;
 const mat=new THREE.MeshBasicMaterial({map,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2,skinning:true,morphTargets:true});
 const layer=new THREE.SkinnedMesh(patch,mat);
 layer.name='Amemori expression';layer.frustumCulled=false;layer.bind(skin.skeleton,skin.bindMatrix);
 layer.morphTargetInfluences=skin.morphTargetInfluences;
 // Stay outside the clothing material pass. Bind in the same space as skin.
 layer.matrixAutoUpdate=false;
 v.scene.add(layer);
 const ctx=canvas.getContext('2d');
 ctx.setTransform(2.56,0,0,2.56,256,0);
 ctx.lineJoin=ctx.lineCap='round';
 return {layer,skin,ctx,map,dispose(){v.scene.remove(layer);patch.dispose();mat.dispose();map.dispose()}};
}

function drawMakeup(ctx,f,op,form,puck,viseme){
 const c=ctx;
 c.clearRect(-100,0,200,150);
 const oval=(x,y,w,h,color)=>{
  c.fillStyle=color;c.beginPath();c.ellipse(x,y,w,h,0,0,Math.PI*2);c.fill();
 };
 const path=(d,color,width)=>{
  const curve=new Path2D(d);
  if(width){c.strokeStyle=color;c.lineWidth=width;c.stroke(curve)}
  else{c.fillStyle=color;c.fill(curve)}
 };
 if(f.Gloom){
  const g=c.createLinearGradient(0,24,0,99);
  g.addColorStop(0,'rgba(44,29,78,'+f.Gloom*.49+')');g.addColorStop(1,'rgba(89,59,116,0)');
  c.fillStyle=g;c.fillRect(-90,18,180,82);
 }
 for(const s of [-1,1]){
  c.save();c.scale(s,1);
  if(f.Cheek){
   c.globalAlpha=f.Cheek;
   c.save();c.translate(46,86);c.scale(1,.59);
   const g=c.createRadialGradient(0,0,1,0,0,28);
   g.addColorStop(0,'rgba(248,72,99,.54)');g.addColorStop(1,'rgba(255,92,112,0)');
   oval(0,0,29,29,g);c.restore();
   if(f.Cheek>.64)path('M37 88l2 -4 M43 89l2 -5 M49 88l2 -4','#dd767d',1);
  }
  if(f.Tear){
   c.globalAlpha=.5+f.Tear*.48;
   const y=f.Tear>.8?67:73, end=y+4+32*f.Tear*f.Tear;
   path('M42 '+y+' Q55 '+(y-2)+' 54 '+(y+4)+' L51 '+end+' Q48 '+(end+6)+' 47 '+end+' L48 '+(y+6)+'Z','#81cbea');
   oval(49,end,2.7,3.5,'#aeebff');oval(50,end-1,1,1.7,'white');
   path('M45 '+(y+1)+' l6 1','#effdff',1.5);
  }
  c.restore();
 }
 if(f.Sweat){
  c.globalAlpha=.6+.4*f.Sweat;
  path('M60 64 Q51 82 60 82 Q69 80 60 64','#7ac6dc');
  path('M59 72 Q56 78 59 79','#e6ffff',1.5);c.globalAlpha=1;
 }
 if(f.AngerMark)path('M-63 34q7 0 7 -7M-52 27q0 7 7 7M-45 38q-7 0 -7 7M-56 45q0 -7 -7 -7','#dc474f',2.1);
 if(f.Shock)path('M-66 37l-4 -8M-61 35l0 -11M-56 36l4 -9','#69517f',1.8);
 if(f.Sparkle){
  c.globalAlpha=f.Sparkle;
  for(const [x,y,r] of [[-60,82,4],[62,79,3.5],[55,85,1.7]]){
   c.save();c.translate(x,y);c.scale(r,r);
   path('M0 -1.4Q.16 -.15 1 0Q.16 .15 0 1.4Q-.16 .15 -1 0Q-.16 -.15 0 -1.4','#fff6bc');c.restore();
  }
  c.globalAlpha=1;
 }
 c.save();c.translate(0,116);
 const w=(12+4*Math.abs(form)+op*3)*(1-.58*puck);
 const corner=-form*(4+op*1.6),h=op*18;
 const mouth=new Path2D();
 mouth.moveTo(-w,corner);
 mouth.quadraticCurveTo(0,-corner-h*.68,w,corner);
 mouth.quadraticCurveTo(0,-corner+h*1.42,-w,corner);
 if(op>.035){
  c.fillStyle='#722f49';c.fill(mouth);
  c.save();c.clip(mouth);
  if(form>.15||['fv','ii','ch','th'].includes(viseme))
   oval(0,-h*.36,w*1.2,viseme==='ch'?6:2.6,'#fff6ec');
  oval(0,h*.75,w*.83,viseme==='th'?7:h*.39,'#f5828b');
  c.restore();
 }
 c.strokeStyle='#803748';c.lineWidth=op>.035?1.14:1.45;c.stroke(mouth);
 if(f.Drool)path('M-12 -1 C-12 6 -17 11 -12 13 Q-9 14 -10 9 L-10 0','#b3edff',2.5);
 if(op<.26)oval(0,4.4+op*8,3.4,.8,'#eaa097');
 c.restore();
}

const lips={sil:[0,0,0],aa:[1,.15,.03],ii:[.32,.86,0],uu:[.23,0,.94],ee:[.6,.65,.05],
 oo:[.82,.1,.88],fv:[.16,-.11,.12],th:[.48,.04,.22],ch:[.35,.12,.54]};
const gaze={tired_daze:[0,-.5],smug_scorn:[.5,-.55],disapprove_cross_arms:[.52,0],
 thinking_chin:[.55,.45],shy_blush:[.58,-.25],quiet_sob:[0,-.55],alert_ready:[-.35,0]};

function makeFace(v){
 const paint=faceSurface(v),pieces=[];
 for(const {mesh} of v.meshes){
  const name=(mesh.userData.name||mesh.name).split('.')[0];
  if(!/^(Almond sclera|Brow|Catchlight|Copper reflection|Cupid lip|Fold|Glint|Iris|Iris rim|Lash tip|Lower iris|Lower lash|Lower lip|Outer lash|Pupil|Upper shade|Winged eyelid)$/.test(name))continue;
  const rest=mesh.geometry,geo=rest.clone();
  mesh.geometry=geo;
  pieces.push({mesh,rest,geo,name,side:rest.attributes.position.getX(0)>0?'L':'R',
   lip:/lip/.test(name),rim:/lash|Lash|eyelid|Fold/.test(name),iris:/ris|Pupil|Catchlight|Glint|reflection|shade/.test(name)});
 }
 if(pieces.length!==35)throw Error('Unexpected face bindings '+pieces.length);
 let lastInk,lastEyes;
 function update(t,action){
  const f=library.states[settings.face].expr;
  const point=paint.skin;
  paint.layer.matrix.copy(point.matrixWorld);paint.layer.matrixWorldNeedsUpdate=true;
  paint.layer.visible=state.layer==='body'||state.layer==='dressed';
  const blink=settings.blink?bell((t+1.31)%3.73,.12,.115):0;
  const open=(1-blink)*(1-(action.id==='bow_thanks'?action.weight:0));
  let [gx,gy]=gaze[settings.face]||[0,0];
  if(settings.gaze!=='off'){
   gx+=tracking.x;gy+=tracking.y;
  }
  if(settings.micro){
   gx+=.075*Math.sin(1.31*t)+.055*Math.sin(3.14*t);
   gy+=.050*Math.cos(1.71*t);
  }
  gx=Math.round(Math.min(.8,Math.max(-.8,gx))*32)/32;
  gy=Math.round(Math.min(.7,Math.max(-.7,gy))*32)/32;
  if(action.id==='look_around')gx=Math.sin(action.u*2*Math.PI)*action.weight;
  const eyeKey=[settings.face,open,gx,gy].join('/');
  if(lastEyes!==eyeKey){
   lastEyes=eyeKey;
   for(const {rest,geo,lip,side,name,rim,iris} of pieces){
    const height=f['Eye'+side+'Open']*open,smile=f['Eye'+side+'Smile'];
    geo.setDrawRange(0,lip||height<.06&&!['Winged eyelid','Lash tip','Brow'].includes(name)?0:Infinity);
    if(!geo.drawRange.count)continue;
    const dst=geo.attributes.position,src=rest.attributes.position;
    for(let i=0;i<dst.count;i++){
     const x=src.getX(i),y=src.getY(i),z=src.getZ(i),u=(Math.abs(x)-.044)/.025;
     let dx=0,dy=0,dz=0;
     if(name==='Brow'){
      dy=.009*f['Brow'+side+'Y']-.007*u*f['Brow'+side+'Angle'];
     }else{
      const arch=.005*(2*smile-1)*(1-u*u);
      const closed=1.507+arch;
      const scale=rim?Math.max(.34,height):height;
      dy=(y-1.511)*(scale-1)+(closed-1.511)*(1-height);
      if(rim&&height<.34)dy-=(.34-height)*.013;
      if(iris){
       dx=.004*gx-(x-(side==='L'?1:-1)*.042)*f.Shock*.43;
       dy+=(.004*gy-(y-1.511)*f.Shock*.43)*height;
       if(name==='Catchlight'&&f.EyeStarry){
        // Pinch the diagonal arcs of the original corneal highlight into four rays.
        const cx=side==='L' ? .03635:-.0475;
        const rx=x-cx,ry=y-1.516;
        const star=2.35/(1+2.45*Math.abs(Math.sin(2*Math.atan2(ry,rx))));
        dx+=f.EyeStarry*(rx*(star-1)+.0025);
        dy+=f.EyeStarry*(ry*(star*1.13-1)-.0025);
        dz+=.0009;
       }
      }
      dz+=.0016*Math.max(0,1-height);
     }
     dst.setXYZ(i,x+dx,y+dy,z+dz-.52*dx*Math.sign(x)+.07*dy);
    }
    dst.needsUpdate=true;
   }
  }
  let [op,form,puck]=lips[settings.mouth]||[f.MouthOpenY,f.MouthForm,f.MouthPucker];
  if(settings.mouth==='auto'){
   if(settings.talk)op=.12+.67*Math.abs(Math.sin(9*t)*Math.cos(3.3*t));
   else if(settings.breath==='panting')op=Math.max(op,.22+.13*Math.sin(7.14*t));
  }
  const ink=settings.face+settings.mouth+Math.round(op*80);
  if(ink!==lastInk){
   drawMakeup(paint.ctx,f,op,form,puck,settings.mouth);
   paint.map.needsUpdate=true;lastInk=ink;
  }
 }
 return {update,dispose(){
  for(const {mesh,rest,geo} of pieces){mesh.geometry=rest;geo.dispose()}
  paint.dispose();
 }};
}
