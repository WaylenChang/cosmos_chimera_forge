"""324F overlap study. R measures unchanged physics, H final fit, J full solve."""
from survey324 import root,base,audit,capture,probe,verify_live
from pathlib import Path
import sys
control=root/'rain82clothF324'
pin='7bd6d6a4d4966b58fed8458f8958dd4aa996deab5d30622bbff7d41b66be4873'
ports=dict(R=19130,H=19131,J=19132)
out=root/'review325'
def player(k):
    data=(control/'studio.js').read_bytes()
    audit.require(audit.digest(data)==pin,'324F drift')
    code=data.decode()
    if k=='F':return code
    def patch(a,b):
        nonlocal code
        code=base.change(code,a,b)
    patch(' function ring290(pieces){',Path('overlap325.js').read_text()+'''
 function record325(s,stage){
  if(!window.rows325||s.part!=='Over skirt'||!s.next)return;
  const w=s.width,axis=new V(),rows=[];
  for(let i=w-1;i<s.n;i+=w){
   let e=0;
   for(let j=i-w+2;j<=i;j++)e+=s.world[j].distanceTo(s.world[j-1])-s.pattern[j].distanceTo(s.pattern[j-1]);
   rows.push([1000*e,1000*lap325(s.world,s.next.world,i,i+1-w,w,axis)]);
  }
  (window.rows325[s.t.m.name]??=[]).push([stage,rows]);
 }
 function ring290(pieces){''')
    for a,b in [('  precondition291(panels,passes);','pre'),('  relax305(panels,12);','strip'),('   for(const s of active)balance313(s);','fit'),('    if(trace)trace[surface.t.m.name].push(thigh.count317(surface));','walls'),('  spread321(panels);','contact')]:
        group='panels' if b in ('pre','strip','contact') else 'active'
        patch(a,('    record325(surface,"walls");' if b=='walls' else '  if(window.rows325)for(const p of '+group+')record325(p,"'+b+'");')+'\n'+a)
    if k=='R':return code
    patch('    s.next.prev=s;','''    s.next.prev=s;
    if(s.part==='Over skirt'){
     const w=s.width,axis=new V();
     s.ease325=new Float64Array(s.n);
     s.floor325=new Float64Array(s.n);
     for(let i=2*w-1;i<s.n;i+=w){
      const lap=lap325(s.pattern,s.next.pattern,i,i+1-w,w,axis);
      if(lap<=0)continue;
      const release=.45*THREE.MathUtils.smoothstep((i+1-w)/(s.n-w),.12,.88);
      s.ease325[i]=lap*release;
      s.floor325[i]=lap*(1-release);
     }
    }''')
    patch('  const d=new V(),axis=new V(),force=new V(),step=new V();\n  const panels=pieces.filter','  const across325=new V();\n  const d=new V(),axis=new V(),force=new V(),step=new V();\n  const panels=pieces.filter')
    patch('       force.addScaledVector(d,s.fabric.give?4:1.5);','''       if(s.ease325){
        if(c===0){d.negate();slide325(s.prev,i+w-1,d,across325);d.negate()}
        else slide325(s,i,d,across325);
       }
       force.addScaledVector(d,s.fabric.give?4:1.5);''')
    if k=='J':
        patch('  const pos=[],prev=[],len=[],pitch=[],axis=[],left=[],right=[],shift=[];','  const pos=[],prev=[],len=[],pitch=[],axis=[],left=[],right=[],shift=[];\n  const ease=new Float64Array(count);')
        patch('closed?s.prev.join[i+s.width-1]:0;','''closed?s.prev.join[i+s.width-1]:0;
    ease[z]=!c&&s.prev?.ease325?s.prev.ease325[i+s.width-1]:0;''')
        patch('sums[i]+len[(i+1)%count];','sums[i]+len[(i+1)%count]+ease[(i+1)%count];')
        patch('     const error=len[j]-l;','''     const residual=len[j]-l;
     const error=residual-THREE.MathUtils.clamp(residual,-ease[j],ease[j]);
     if(ease[j]&&!error){a.setScalar(0);b.setScalar(0)}''')
        patch('     const d=k*(size-q[i].distanceTo(t.pattern[j]))/size;','''     const residual=size-q[i].distanceTo(t.pattern[j]);
     const ease=t!==s&&t.ease325?t.ease325[j]:0;
     const d=k*(residual-THREE.MathUtils.clamp(residual,-ease,ease))/size;''')
    return code
def build(k,stage=False):
    room=root/('rain82cloth'+k+'325')
    code=player(k)
    if stage:
        base.source.prior.verify(True,room,player('F'),ports[k])
        for f in ['studio.js','amemori_sumiha.glb','weave.wasm']:
            audit.require(base.source.digest(room/f)==base.source.digest(control/f),f)
        (room/'studio.js').write_bytes(code.encode())
    base.source.prior.verify(False,room,code,ports[k])
    for f in ['amemori_sumiha.glb','weave.wasm']:
        audit.require(base.source.digest(room/f)==base.source.digest(control/f),f)
    return room
def instrument():
    p=base.change(probe(),'window.slipTrace322=[];','window.rows325=steps.includes(step)?{}:null;window.slipTrace322=[];')
    p=base.change(p,'cut:window.cut323','stages:window.rows325,cut:window.cut323')
    p=base.change(p,'  e.join=gap(0);e.slide=gap(n-w);','''  e.join=gap(0);e.slide=gap(n-w);
  const axis=new V();
  e.lap325=[];
  for(let i=w-1;i<n;i+=w){
   const j=i+1-w;
   const lap=(x,y,h)=>{
    axis.subVectors(x[i+h],x[j+h]).add(new V().subVectors(y[i+h],y[j+h])).normalize();
    return 1000*axis.dot(new V().subVectors(x[i+h],y[j+h]));
   };
   e.lap325.push([lap(rest,next.rest,0),lap(world,next.world,0),lap(world,next.world,n)]);
  }''')
    return base.change(p,'for(const t of times){',"if(c.name==='chr_idle')times.length=3;for(const t of times){")
def run(k,group):
    room=build(k)
    verify_live(room,ports[k])
    p=capture.probe
    p.source.probe=instrument
    seq=['pet_s']
    if group=='checks':
        p.groups['standing']={'idle':[1]}
        schedule=p.schedule
        def plan(names):
            a=schedule(names)
            audit.require(a[0][1]=='chr_idle','idle')
            a[0][3]=3
            return a
        p.schedule=plan
        seq=['idle','getup','defeated','dodge_miss']
    p.run(room,ports[k],k+group,seq)
if __name__=='__main__':
    mode,k,*args=sys.argv[1:]
    if mode=='serve':
        base.source.wasm97.DST=build(k)
        base.source.wasm97.serve()
    elif mode=='stage':build(k,True)
    elif mode=='run':run(k,*args)
