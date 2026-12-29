"""Independent tangential history on the 321 support grid."""
import sys
from pathlib import Path
import survey321 as base
from survey321 import source,change
PIN='9a465cc60a51a998a45179855ab6e13c8626039cbf36fe44920616d8d4768ec5'
room=base.room.parent/'rain82cloth322'
def candidate():
    code=base.candidate()
    if source.digest(base.room/'studio.js')!=PIN:raise ValueError('321 drift')
    source.prior.verify(False,base.room,code,19122)
    def patch(a,b):
        nonlocal code
        code=change(code,a,b)
    patch('function skirtMaterial(targets,depth,columns,closed){',Path(__file__).with_name('slip322.js').read_text()+'function skirtMaterial(targets,depth,columns,closed){')
    patch(' return (dt,legs,support)=>{',' const slip=closed?slip322(nodes,free,index,rows,material.give>0):null;\n return (dt,legs,support)=>{')
    patch('phase=reset?1:t;step318++;legs.frame318(phase);','phase=reset?1:t;step318++;legs.frame318(phase,reset?phase:(step318/steps),h);\n    if(slip)slip.begin(reset&&step318===0);')
    patch('const red=material.give>0;\n  solveFabric({steps,h,reset,fixed,free,links,drag:5,','const red=material.give>0;\n  solveFabric({steps,h,reset,fixed,free,links,drag:5,dissipate:slip?.advance,')
    patch('if(red&&pass===5)(support[step318]??=[])[k]=q.x.clone();','''if(red&&pass===5){
       const point=q.x.clone();
       point.velocity322=new V().subVectors(q.x,q.last).multiplyScalar(1/h);
       (support[step318]??=[])[k]=point;
      }''')
    patch(' function frame318(t){',''' const previous322=new M();
 let h322=0;
 function frame318(t,before,h){
  h322=h;
  for(let i=0;i<16;i++)previous322.elements[i]=oldHip.elements[i]*(1-before)+inv.elements[i]*before;
  previous322.invert();''')
    patch('  if(base){\n   other318','  let layer322=false;\n  if(base){\n   other318')
    patch('   depth=Math.max(depth,(x.x*other318.x+x.z*other318.z)/r+.006-r);','''   const layer=(x.x*other318.x+x.z*other318.z)/r+.006-r;
   layer322=layer>depth;
   depth=Math.max(depth,layer);''')
    patch('  node.loaded318=true;', '''  node.loaded318=true;
  const s=node.slip322;
  if(s){
   s.normal.copy(normal318).transformDirection(toWorld);
   s.load+=load*Math.min(depth,gap===.009?.002:.0004)/normal318.length();
   if(layer322)s.base.copy(base.velocity322);
   else s.base.copy(x).applyMatrix4(previous322).sub(node.x).multiplyScalar(-1/h322);
  }''')
    patch('function skirtMaterial(targets,depth,columns,closed){','function skirtMaterial(targets,depth,columns,closed,transport=false){')
    patch('const slip=closed?slip322','const slip=transport?slip322')
    patch('if(group.length)solvers.push(skirtMaterial(group,length,width,closed));','''if(group.length){
     if(closed)solvers.push(skirtMaterial(group,length,width,closed,true));
     solvers.push(skirtMaterial(group,length,width,closed));
    }''')
    patch('  const support=[];for(const solve of solvers)solve(dt,legs,support);','''  const support=[],moving=[];
  for(const solve of solvers)solve(dt,legs,support,moving);''')
    patch(' return (dt,legs,support)=>{',''' return (dt,legs,support,moving)=>{
  if(transport)support=moving;''')
    patch('  for(const {map,p,t} of pieces){','''  if(transport){
   for(const {t} of pieces)t.carrier322=nodes;
   return;
  }
  for(const {map,p,t} of pieces){
   if(closed){
    const live=t.carrier322;
    const motion=t.slip322??=map.map(()=>new V());
    const diff=nodes.map((q,j)=>new V().subVectors(live[j].x,q.x));
    for(const {i,index:k,next:l,a,b} of map){
     motion[i].lerpVectors(diff[k],diff[l],a);
     tmp.lerpVectors(diff[k+columns],diff[l+columns],a);
     motion[i].lerp(tmp,b);
    }
   }''')
    patch('  for(const s of ring)slide321(s);','''  for(const s of ring)slide321(s);
  for(const s of ring)if(s.t.slip322)slide321(s,true);''')
    patch(' function slide321(s){',' function slide321(s,transport=false){')
    patch('  let best=0,solution=null;', '''  const proposals=[smooth,supported,direct];
  if(transport){
   const field=offset.map((_,r)=>{
    const v=new V();
    if(r)for(let c=0;c<w;c++)v.add(s.t.slip322[r*w+c]);
    return v.divideScalar(w);
   });
   const energy=Math.sqrt(field.reduce((a,v)=>a+v.lengthSq(),0)/rows);
   if(energy<.00001)return;
   const weight=Math.min(1,energy/.006);
   const flow=field.map((v,r)=>v.clone().lerp(field[rows-1],r/(rows-1)).multiplyScalar(r/(rows-1)));
   const guided=field.map((v,r)=>v.clone().addScaledVector(shared,energy*r/(rows-1)));
   const bend=supported.map((v,r)=>v.clone().multiplyScalar(weight).addScaledVector(field[r],.35));
   const fall=smooth.map((v,r)=>v.clone().multiplyScalar(weight).addScaledVector(flow[r],.25));
   proposals.splice(0,3,field,flow,guided,bend,fall);
  }
  let best=0,solution=null;''')
    patch('for(const target of [smooth,supported,direct])','for(const target of proposals)')
    patch('const score=drop+hem.distanceTo(pin)-chord;', '''const score=drop+hem.distanceTo(pin)-chord;
   if(transport&&drop<0)continue;''')
    return code
if __name__=='__main__':
    code=candidate()
    if sys.argv[1]=='--serve':
        if not room.exists():source.prior.verify(True,room,base.candidate(),19123)
        if (room/'studio.js').read_bytes()!=code.encode():
            source.prior.verify(False,room,base.candidate(),19123)
            (room/'studio.js').write_bytes(code.encode())
    source.prior.verify(False,room,code,19123)
    for n in ['amemori_sumiha.glb','weave.wasm']:
        assert source.digest(room/n)==source.digest(base.room/n)
    print(source.digest(room/'studio.js'),flush=True)
    if sys.argv[1]=='--serve':
        source.wasm97.DST=room
        source.wasm97.serve()
    else:
        import focus318 as capture
        out,*names=sys.argv[1:]
        def probe():
            return change(change(capture.instrument(),'window.trace318=steps.includes(step)?{}:null;','window.slipTrace322=[];window.trace318=steps.includes(step)?{}:null;'),'extra,trace:window.trace318','extra,slip:window.slipTrace322,trace:window.trace318')
        capture.probe.source.probe=probe
        capture.probe.run(room,19123,out,names)
