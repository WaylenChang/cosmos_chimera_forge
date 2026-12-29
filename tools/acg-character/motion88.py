"""Stage a local derivative without modifying the control."""
import json
from pathlib import Path
from resume_amemori import PORTS
from check_sleeve_builders import prepare

src, dst, write = prepare(88)
here = Path(__file__).parent
s = (src/'studio.js').read_text(encoding='utf8')
def edit(old,new):
    global s
    if s.count(old)!=1:
        raise ValueError(old)
    s=s.replace(old,new)

start=s.index('function bob85(')
end=s.index('// World-space residual modes',start)
edit(s[start:end],(here/'motion88.js').read_text(encoding='utf8'))
for function in ['function cloth86(view){','function mount85(view,state){']:
    edit(function,function+'\n const bob85=support88(view);')
edit(' const roots=array(),seam=array(),last=array();',''' const roots=array(),seam=array(),last=array();
 const tracks=roots.map(()=>motion88()),origin=vec();''')
edit('  const reset=!ready||dt<0||roots[cols].distanceTo(last[cols])>.34;', '''  origin.setFromMatrixPosition(skin.bones[hips].matrixWorld);
  const reset=!ready||!(dt===0||dt>1e-5&&dt<=.16)||
   roots.some((p,i)=>p.distanceTo(last[i])>(dt===0?1e-6:.34));
  for(let i=0;i<=cols;i++)tracks[i].sample(roots[i],origin,reset?-1:dt);''')
edit('     p.addScaledVector(delta,.86-.62*t);','''     // Transport the relative state with the entire seam. Only the
     // relative velocity and effective gravity change the free shape.
     p.add(delta);''')
edit('     p.add(velocity);p.y-=9.81*h*h;', '''     // The surrounding fabric shares abrupt seam loads. Limit only the
     // extra pull on this compliant mode, preserving full gravity.
     tmp.copy(tracks[i].load);
     tmp.y+=9.81;
     tmp.multiplyScalar(1/Math.sqrt(1+tmp.lengthSq()/25));
     tmp.y-=9.81;
     p.add(velocity).addScaledVector(tmp,h*h);''')
edit('     const p=grid[j][i],old=prev[j][i],t=j/rows;', '     const p=grid[j][i],old=prev[j][i];')

write('studio.js',s.replace(src.name,dst.name))
write('stage.json',json.dumps(dict(port=PORTS[88])))
for name in ['probe.js','contact.js']:
    write(name,(src/name).read_text(encoding='utf8'))
write('run.js',(here/'probe_motion88.js').read_text(encoding='utf8'))
runner=(src/'verify.cjs').read_text(encoding='utf8')
runner=runner.replace('18887','18889').replace('18886','18887')
runner=runner.replace('rain82cloth86',src.name).replace('BASE86','BASE87')
runner=runner.replace('views[0]?.bones.size===276','views[0]?.bones.size===276 && !!views[0].bendBands')
runner=runner.replace("process.env.CONTACT?'contact.js'", "process.env.RUN88?'run.js':process.env.CONTACT?'contact.js'")
write('verify.cjs',runner)
