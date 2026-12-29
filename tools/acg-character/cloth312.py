"""Keep world-space cloth history through a repeat of a travelling root."""
from cloth309 import room as base,digest,publish,wasm97
from survey309 import player
from probe214 import change
from pathlib import Path
import sys,shutil
room=base.parent/'rain82cloth312'
here=Path(__file__).parent

def candidate():
    assert digest(base/'studio.js')==player
    s=(base/'studio.js').read_text(encoding='utf8')
    marker='function update26(view,time,role){'
    s=change(s,marker,(here/'cycleShift312.js').read_text()+marker)
    s=change(s,' let dt=time-state.time;', ' const previous312=state.time;\n let dt=time-state.time;')
    s=change(s,' state.clip=view.clip;\n if(role===\'amemori_sumiha\'){',""" const repeat312=state.clip===view.clip;
 state.clip=view.clip;
 if(role==='amemori_sumiha'){
  view.cloth86??=cloth86(view);
  view.cloth86.shift312=repeat312?cycleShift312(view,previous312,time,elapsed):null;""")
    s=change(s,'  state.swing85.advance(elapsed);\n  view.cloth86??=cloth86(view);','  state.swing85.advance(elapsed);')
    # The solver overwrites last/start before use. Only previous world
    # positions and targets move. Neither velocities nor body assets move.
    s=change(s,' return dt=>{\n  let reset=!ready||dt<0||dt>.16;', ''' return (dt,shift)=> {
  if(ready&&shift)for(const q of nodes){q.x.add(shift);q.end.add(shift)}
  let reset=!ready||dt<0||dt>.16;''')
    s=change(s,' return (targets,dt)=>{\n  const active=', ' return (targets,dt,shift)=>{\n  const active=')
    s=change(s,'for(const solve of solvers)solve(dt);','for(const solve of solvers)solve(dt,shift);')
    s=change(s,'view.cloth86.skirts(targets,view.cloth86.elapsed)','view.cloth86.skirts(targets,view.cloth86.elapsed,view.cloth86.shift312)')
    s=change(s,'  routed162=false;\n  for(const p of panels)p.read();','''  routed162=false;
  const shift=view.cloth86?.shift312;
  if(ready&&shift){
   for(const j of joints)j.to.add(shift);
   for(const q of fixed)q.x.add(shift);
   for(const q of particles164)q.x.add(shift);
   pivot164.add(shift);
   if(valid215)for(const face of support242)for(const x of face)x.add(shift);
  }
  for(const p of panels)p.read();''')
    s=change(s,' function fit(profile,pattern,frame,dt){',''' function fit(profile,pattern,frame,dt,shift){
  if(ready&&shift)for(const q of nodes){q.x.add(shift);q.end.add(shift)}''')
    s=change(s,'h.strap.fit(profile,pattern,frame,api.interval);','h.strap.fit(profile,pattern,frame,api.interval,api.shift312);')
    s=change(s,' function advance(direction,dt){\n  root.start.copy(root.end);',''' function advance(direction,dt,shift){
  if(ready&&shift){root.end.add(shift);joint.x.add(shift);end.x.add(shift)}
  root.start.copy(root.end);''')
    s=change(s,'a.fabric.advance(axis,interval);','a.fabric.advance(axis,interval,view.cloth86.shift312);')
    return s

def stage():
    code=candidate()
    if room.exists():
        assert (room/'studio.js').read_bytes()==code.encode()
        return
    room.mkdir()
    for k in ('weave.c','weave.wasm'):shutil.copyfile(base/k,room/k)
    publish(base,room,code,19109,19112)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
