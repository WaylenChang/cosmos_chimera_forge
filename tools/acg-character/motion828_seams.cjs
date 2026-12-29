// Evaluate only the repeating boundary. This is not a cloth or pacing test.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
function survey(){
 const p=playback96;
 p.stop();cancelAnimationFrame(frame);
 const original=views[0],data=[],errors=[];
 const channels=['Hips','RightHand','LeftHand','RightFoot','LeftFoot'];
 const position=o=>o.getWorldPosition(new THREE.Vector3());
 const compare=(a,b)=>Math.max(...a.map((q,j)=>q.distanceTo(b[j])));
 for(const c of asset.actualClips.values()){
  const plan=p.plan828(c);
  if(!plan)continue;
  try{
   const clone=new THREE.Group(),bones=new Map(),mapping=new Map([[original.clone,clone]]);
   function copy(o){
    if(mapping.has(o))return mapping.get(o);
    const n=o.isBone?new THREE.Bone():new THREE.Group();
    n.name=o.name;n.position.copy(o.position);n.quaternion.copy(o.quaternion);n.scale.copy(o.scale);
    mapping.set(o,n);copy(o.parent).add(n);
    return n;
   }
   for(const [name,o] of original.bones)bones.set(name,copy(o));
   const mixer=new THREE.AnimationMixer(clone),action=mixer.clipAction(c).setLoop(THREE.LoopOnce,1).play();
   action.clampWhenFinished=true;
   const skin=[...original.skeletons.values()][0];
   const skeletons=new Map([[0,{bones:skin.bones.map(o=>mapping.get(o)),boneInverses:skin.boneInverses}]]);
   const v={scene:new THREE.Scene(),clip:c,clone,bones,mixer,skeletons,meshes:[]};
   v.scene.add(clone);
   window.armPair814(v,action);
   const {ticks,tail}=plan;
   let prev,first,last,maxBody=0,maxProp=0,propAngle=0,entryStep,exitStep,endGap,toolGap,repeat=0;
   function pose(j){
    restore828(v);action.enabled=true;action.paused=false;
    if(!sample828(v,j/30,action))throw Error('inactive');
    clone.updateMatrixWorld(true);
    window.armed803.place828(v,j/30);v.repeat828?.place();
    const body=channels.map(k=>position(bones.get(k)));
    const obj=v.studioProp;
    const prop=obj&&position(obj),rot=obj&&obj.getWorldQuaternion(new THREE.Quaternion());
    if(!body.every(a=>Number.isFinite(a.length()))||prop&&!Number.isFinite(prop.length()+rot.length()))throw Error('nonfinite');
    return {body,prop,rot};
   }
   first=pose(0);
   for(let j=ticks-2;j<=ticks+tail+2;j++){
    const state=pose(j);
    if(prev){
     const step=compare(prev.body,state.body);
     if(j===ticks)entryStep=step;
     if(j===ticks+tail)exitStep=step;
     if(j>ticks&&j<=ticks+tail){
      maxBody=Math.max(maxBody,step);
      if(prev.prop&&state.prop){
       maxProp=Math.max(maxProp,prev.prop.distanceTo(state.prop));
       propAngle=Math.max(propAngle,prev.rot.angleTo(state.rot));
      }
     }
    }
    if(j===ticks+tail){
     endGap=compare(first.body,state.body);
     if(first.prop&&state.prop)toolGap=first.prop.distanceTo(state.prop);
    }
    prev=state;
   }
   last=pose(2*(ticks+tail));
   repeat=compare(first.body,last.body);
   data.push({name:c.name,tail,entryStep,exitStep,maxBody,maxProp,propAngle,endGap,toolGap,repeat});
  }catch(e){
   errors.push([c.name,String(e.stack).slice(0,330)]);
   if(errors.length>=8)break;
  }
 }
 return {data,errors};
}
module.exports=async({ev,save,tag})=>{
 const js=fs.readFileSync(path.join(__dirname,'../../Art/_incoming/astraArt18/fitting/motion'+tag,'studio.js'),'utf8');
 function cut(a,b){
  const i=js.indexOf(a),j=js.indexOf(b,i+1);
  assert(i>0&&j>i);return js.slice(i,j);
 }
 const code=cut('function restore813(','function plant813(')+cut('function joint814(','function relay819(')+
  cut('function grasp814(','function sequenceSample804(')+cut('const plans828=','const routes815=');
 const report=await ev('(()=>{'+code+'\nreturn ('+survey.toString()+')()})()');
 save('seams',report);
 console.log('Seams',report.data.length,report.errors.slice(0,2));
 for(const metric of ['entryStep','exitStep','maxBody','maxProp','propAngle','endGap','toolGap','repeat']){
  const rows=report.data.filter(r=>r[metric]!=null).sort((a,b)=>b[metric]-a[metric]);
  console.log(metric,rows.length,rows.slice(0,3).map(q=>[q.name,q[metric]]));
 }
 assert.equal(report.errors.length,0);assert.equal(report.data.length,1561);
 assert(report.data.every(q=>q.endGap<1e-5&&q.repeat<1e-5&&!(q.toolGap>1e-5)));
};
