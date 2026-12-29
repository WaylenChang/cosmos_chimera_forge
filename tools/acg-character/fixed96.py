"""Stage the fixed-step Amemori room beside the unchanged 95 control."""
from pathlib import Path
from shutil import copyfile
from hashlib import sha256
from fast_fit95 import BASE, ROLES


def optimize(text):
    # The shoulder projection already evaluates these bone transforms. Their
    # lifetime is one band solve; never reuse them on a different pose.
    def patch(a,b):
        nonlocal text
        if text.count(a)!=1:
            raise ValueError(a)
        text=text.replace(a,b)

    patch("function write(m,p,i,v){", """const identity96=new T.Matrix4();
  let projected95;
  function write(m,p,i,v){
   const bones=projected95.get(m.skeleton);""")
    patch("const projected95=new Map();","projected95=new Map();")
    patch("    bone.multiplyMatrices(m.skeleton.bones[k].matrixWorld,m.skeleton.boneInverses[k]);",
          """    const matrix=bones?.[k]??bone.multiplyMatrices(m.skeleton.bones[k].matrixWorld,m.skeleton.boneInverses[k]);""")
    patch("skin.elements[h]+=w*bone.elements[h];","skin.elements[h]+=w*matrix.elements[h];")
    patch("skin.multiply(m.bindMatrix).premultiply(m.bindMatrixInverse).premultiply(m.matrixWorld).premultiply(frame);",
          """if(!m.bindMatrix.equals(identity96))skin.multiply(m.bindMatrix);
   if(!m.bindMatrixInverse.equals(identity96))skin.premultiply(m.bindMatrixInverse);
   if(!m.matrixWorld.equals(identity96))skin.premultiply(m.matrixWorld);
   skin.premultiply(frame);""")
    # The previous attachment draw is restored before each tick. Its vertex
    # deformation is disposable; its springs still advance on every tick.
    patch(' state.swing85?.draw();', ' if(view.defer96)view.draw96=state.swing85;\n else state.swing85?.draw();')
    # Refit each leaf once. Preserve the old padding check on actual hits
    # instead of building six additional bounds per triangle, every tick.
    start=text.index('     f.x0=Math.min(a.x,b.x,c.x)-.046;')
    patch(text[start:text.index('    }',start)],'')
    patch("""    if((skipSleeves&&f.sleeve)||x<f.x0||x>f.x1||y<f.y0||y>f.y1||z<f.z0||z>f.z1)continue;
    if(ray.intersectTriangle(f.a,f.b,f.c,false,hit))d=Math.min(d,ray.origin.distanceTo(hit));""",
          """    if(skipSleeves&&f.sleeve)continue;
    const {a,b,c}=f;
    if(!ray.intersectTriangle(a,b,c,false,hit))continue;
    if(x<Math.min(a.x,b.x,c.x)-.046||x>Math.max(a.x,b.x,c.x)+.046||
       y<Math.min(a.y,b.y,c.y)-.046||y>Math.max(a.y,b.y,c.y)+.046||
       z<Math.min(a.z,b.z,c.z)-.046||z>Math.max(a.z,b.z,c.z)+.046)continue;
    d=Math.min(d,ray.origin.distanceTo(hit));""")
    # The moving seam is fixed during the five constraint passes. Only
    # hoist quantities invariant over a column, row or integration interval.
    patch(' const roots=array(),seam=array(),last=array();',
          """ const roots=array(),seam=array(),last=array();
 const widths96=new Float64Array(cols+1),springs96=new Float64Array(rows+1);
 const loads96=array();""")
    patch('  const steps=reset?78:Math.ceil(dt*120),h=reset?1/120:dt/steps;',
          """  const steps=reset?78:Math.ceil(dt*120),h=reset?1/120:dt/steps;
  const damping96=Math.exp(-9*h);
  for(let j=1;j<=rows;j++)springs96[j]=1-Math.exp(-h*h*390*(down*S(0,.12,j*pitch)));
  for(let i=0;i<=cols;i++){
   const load=loads96[i].copy(tracks[i].load);
   load.y+=9.81;
   load.multiplyScalar(1/Math.sqrt(1+load.lengthSq()/25));
   load.y-=9.81;
  }""")
    patch('(prior?h/prior:1)*Math.exp(-9*h)', '(prior?h/prior:1)*damping96')
    patch("""     tmp.copy(tracks[i].load);
     tmp.y+=9.81;
     tmp.multiplyScalar(1/Math.sqrt(1+tmp.lengthSq()/25));
     tmp.y-=9.81;
     p.add(velocity).addScaledVector(tmp,h*h);""",
          '     p.add(velocity).addScaledVector(loads96[i],h*h);')
    patch("""    const gather=down*S(0,.12,j*pitch);
    const spring=1-Math.exp(-h*h*390*gather);""", '    const spring=springs96[j];')
    patch("""   for(let pass=0;pass<5;pass++){
    for(let j=1;j<=rows;j++){
     const row=grid[j];""",
          """   for(let i=1;i<=cols;i++)widths96[i]=Math.max(.012,grid[0][i].distanceTo(grid[0][i-1]));
   for(let pass=0;pass<5;pass++){
    for(let j=1;j<=rows;j++){
     const row=grid[j];""")
    patch("""       const w=grid[0][i].distanceTo(grid[0][i-1]);
       constrain(row[i-1],p,Math.max(.012,w),.53,true);""",
          '       constrain(row[i-1],p,widths96[i],.53,true);')
    patch("""  delta.subVectors(q,p);
  const correction=weight*(1-length/Math.max(delta.length(),1e-7));
  q.addScaledVector(delta,free?-.5*correction:-correction);
  if(free)p.addScaledVector(delta,.5*correction);""",
          """  const x=q.x-p.x,y=q.y-p.y,z=q.z-p.z;
  const correction=weight*(1-length/Math.max(Math.sqrt(x*x+y*y+z*z),1e-7));
  const scale=free?-.5*correction:-correction;
  q.x+=x*scale;q.y+=y*scale;q.z+=z*scale;
  if(free){p.x+=x*(.5*correction);p.y+=y*(.5*correction);p.z+=z*(.5*correction)}""")
    return text.encode()


def stage():
    src = BASE / 'rain82perf95'
    dst = BASE / 'rain82perf96'
    dst.mkdir(exist_ok=True)
    player = (src / 'studio.js').read_bytes()
    if sha256(player).hexdigest() != '7604c0f3b9ce171ed6b92b34ba26aa3c9085d79499c427696dec032399cae4dd':
        raise ValueError('Unexpected 95 player')
    for role in ROLES:
        source = src / (role + '.glb')
        target = dst / source.name
        if not target.exists():
            copyfile(source, target)
        if sha256(source.read_bytes()).digest() != sha256(target.read_bytes()).digest():
            raise ValueError(role)
    (dst / 'studio.js').write_bytes(optimize(player.decode()) + b'\n;' + Path(__file__).with_name('playback96.js').read_bytes())
    (dst / 'stage.json').write_text('{"port":18897}')
    for name in ('verify.cjs','probe.js','contact.js'):
        (dst / name).write_bytes((src / name).read_bytes().replace(b'18896/',b'18897/'))


if __name__ == '__main__':
    stage()
