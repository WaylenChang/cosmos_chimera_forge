"""Derive contact reach from each yarn and its mounted waistband."""
from cloth298 import room as base,ROOT,digest,publish,wasm97,hold,change
import shutil,sys
room=ROOT/'rain82cloth299'


def material(code):
    code=change(code,' function fit(mesh,p,gap){',''' const paths299=new WeakMap();
 function yarn299(mesh,p){
  if(arm)return null;
  const w=p.count===570?15:p.count===1458?27:/^(Pennant|Prayer_slip)/.test(mesh.name)?4:0;
  if(!w)return null;
  const cut=mesh.geometry.userData.cut156;
  if(!cut||cut.count!==p.count)throw Error('Missing garment cut');
  if(!paths299.has(cut)){
   const n=p.count/2,span=new Float64Array(n),a=new V(),b=new V();
   for(let i=w;i<n;i++){
    span[i]=span[i-w]+a.fromBufferAttribute(cut,i).distanceTo(b.fromBufferAttribute(cut,i-w));
   }
   paths299.set(cut,{w,n,span,pins:Array.from({length:w},()=>new V())});
  }
  const yarn=paths299.get(cut);
  const frame=new M().multiplyMatrices(inv,mesh.matrixWorld);
  for(let c=0;c<w;c++){
   const pin=yarn.pins[c].fromBufferAttribute(p,c);
   mesh.boneTransform(c,pin).applyMatrix4(frame);
  }
  return yarn;
 }
 function fit(mesh,p,gap){
  const yarn=yarn299(mesh,p);''')
    code=change(code,'   const before=offset.copy(q);\n   if(!arm){','''   const before=offset.copy(q);
   const span=yarn?yarn.span[i%yarn.n]:Math.max(0,1.071-y);
   if(yarn&&!span)continue;
   if(yarn){''')
    code=change(code,'    const span=Math.max(0,1.071-y);','    const pin=yarn.pins[i%yarn.w];')
    code=change(code,'''      const reach=Math.sqrt(Math.max(0,span*span-(1.071-h)**2));
      return skin+gap-Math.max(r,.134+reach);''','''      // Intersect the yarn reach sphere with this radial half-line.
      const along=(pin.x*q.x+pin.z*q.z)/r;
      const side=(pin.x*q.z-pin.z*q.x)/r;
      const reach=Math.sqrt(Math.max(0,span*span-(pin.y-h)**2-side*side));
      return skin+gap-Math.max(r,along+reach);''')
    return change(code,'    q.lerp(before,1-smooth26(0,.087,1.071-y));','    q.lerp(before,1-smooth26(0,.087,span));')


def stage():
    assert digest(base/'studio.js')=='41b94633009a310748953c20e72de36761e4ceffc7fd58e15beeffe0a63473b3'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19098,19099)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
