"""Filter the displacement field across material rows, retaining gross translation."""
from free246 import room,trial,change


def material(code,gain,span):
    marker=' function route185(){'
    code=change(code,marker,""" const suspension248=rest.map(p=>p.map(()=>new V()));
 const displacement248=rest.map(p=>p.map(()=>new V()));
 function flex248(span,gain){
  const delta=new V();
  for(let f=0;f<2;f++){
   const p=draw154[f],v=displacement248[f],ref=suspension248[f];
   for(let i=0;i<N;i++)v[i].subVectors(p[i],ref[i]);
   for(let i=6*W;i<N-W;i++){
    const row=Math.floor(i/W),weight=gain*smooth26(6,14,row);
    const l=Math.min(span,row-4),h=Math.min(span,40-row);
    delta.lerpVectors(v[i-l*W],v[i+h*W],l/(l+h)).sub(v[i]);
    p[i].addScaledVector(delta,weight);
   }
  }
 }
"""+marker)
    code=change(code,'trace163("woven");for(let k=0;k<18;k++){turn163(draw154,.20);weave(true);',
                f'trace163("woven");copy185(suspension248,draw154);for(let k=0;k<18;k++){{turn163(draw154,.20);weave(true);flex248({span},{gain});')
    return code


if __name__=='__main__':
    code=(room/'studio.js').read_text(encoding='utf8')
    for gain,span in [(.24,4),(.38,8)]:
        trial(material(code,gain,span),'flex248_'+str(span))
