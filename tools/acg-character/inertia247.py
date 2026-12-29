"""Proximal displacement along the moving suspension direction during strain projection."""
from free246 import room,trial,change


def material(code,gain,turn):
    marker=' function route185(){'
    code=change(code,marker,""" const suspension247=rest.map(p=>p.map(()=>new V()));
 function inertia247(gain){
  const d=new V();
  for(let f=0;f<2;f++)for(let i=8*W;i<N;i++){
   const x=draw154[f][i],p=suspension247[f][i];
   // Resist displacement along the current swing. Keep lateral sliding free.
   const pull=d.subVectors(p,x).dot(axis164);
   const weight=smooth26(8,32,i/W)*smooth26(0,30,i%W);
   x.addScaledVector(axis164,gain*weight*pull);
  }
 }
"""+marker)
    code=change(code,'trace163("woven");for(let k=0;k<18;k++){turn163(draw154,.20);weave(true);',
                f'trace163("woven");copy185(suspension247,draw154);for(let k=0;k<18;k++){{turn163(draw154,{turn});weave(true);inertia247({gain});')
    return code


if __name__=='__main__':
    code=(room/'studio.js').read_text(encoding='utf8')
    for gain in [.15,.45]:
        trial(material(code,gain,.2),'inertia247_'+str(round(gain*100)))
