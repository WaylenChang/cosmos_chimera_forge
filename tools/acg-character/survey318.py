"""Build a separate mounted player from the verified 317 control."""
import sys
from pathlib import Path
import survey317 as base
from survey317 import source, change
room=base.room.parent/'rain82cloth318'
def candidate():
    base.verify()
    s=base.candidate()
    def patch(a,b):
        nonlocal s
        s=change(s,a,b)
    patch(' return {update,fit,support}',Path(__file__).with_name('slide318.js').read_text()+' return {update,fit,support,advance318,frame318,slide318}')
    patch('  legs73.update();','')
    patch('const finish=view.cloth86.skirts(targets,view.cloth86.elapsed);','legs73.advance318();const finish=view.cloth86.skirts(targets,view.cloth86.elapsed,legs73);')
    patch(' return (targets,dt)=>{',' return (targets,dt,legs)=>{')
    patch('for(const solve of solvers)solve(dt);','const support=[];for(const solve of solvers)solve(dt,legs,support);')
    patch(' let ready=false;\n return dt=>{\n  let reset=!ready',' let ready=false;\n return (dt,legs,support)=>{\n  let reset=!ready')
    patch('  solveFabric({steps,h,reset,fixed,free,links,drag:5,','''  let phase=0,step318=-1;
  const red=material.give>0;
  solveFabric({steps,h,reset,fixed,free,links,drag:5,''')
    patch('support:t=>{for(const q of free)q.target.lerpVectors(q.start,q.end,t)}','''support:t=>{
    phase=reset?1:t;step318++;legs.frame318(phase);
    for(const q of free){q.loaded318=false;q.target.lerpVectors(q.start,q.end,t)}
   }''')
    patch('const reach=.003+.042*q.r/rows;', '''const reach=.003+.042*q.r/rows+(q.loaded318?.008*q.r/rows:0);''')
    patch('else if(pass===5)q.x.addScaledVector(delta,-.012);','''else if(pass===5&&!q.loaded318)q.x.addScaledVector(delta,-.012);
     if(closed||columns===8){
      const k=index(q.r,q.c);
      legs.slide318(q,phase,red?.009:closed?.016:.025,!red&&closed?support[step318]?.[k]:null);
      if(red&&pass===5)(support[step318]??=[])[k]=q.x.clone();
     }''')
    patch('  recover:s=>recover317','  count317,nearest303,\n  recover:s=>recover317')
    patch('  const panels=surfaces.filter(s=>!s.tube);','''  const panels=surfaces.filter(s=>!s.tube);
  const trace=window.trace318;
  if(trace)for(const s of panels)trace[s.t.m.name]=[thigh.count317({...s,world:s.move}),thigh.count317(s)];''')
    patch('    if(strength&&thigh.intersects(surface))','    if(trace)trace[surface.t.m.name].push(thigh.count317(surface));\n    if(strength&&thigh.intersects(surface))')
    patch('   thigh.recover(surface);','   thigh.recover(surface);if(trace)trace[surface.t.m.name].push(thigh.count317(surface));')
    patch(' function cloth290(pieces,passes){',Path(__file__).with_name('tangent318.js').read_text()+' function cloth290(pieces,passes){')
    patch('   cloth290(active,48);',"""   if(!strength)for(const s of active)if(s.fabric.give&&thigh.intersects(s))tangent318(s);
   cloth290(active,48);""")
    return s
def verify(build=False):
    code=candidate()
    if build:
        if not room.exists():source.prior.verify(True,room,code,19118)
        elif (room/'studio.js').read_bytes()!=code.encode():raise FileExistsError('Preserve the measured player')
    source.prior.verify(False,room,code,19118)
    for f in ['amemori_sumiha.glb','weave.wasm']:
        assert source.digest(room/f)==source.digest(base.room/f)
    print(source.digest(room/'studio.js'),flush=True)
if __name__=='__main__':
    verify('--build' in sys.argv)
    if '--serve' in sys.argv:
        source.wasm97.DST=room
        source.wasm97.serve()
