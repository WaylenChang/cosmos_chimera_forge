"""Remove rigid translation from every transverse tension mode."""
from free246 import room,trial,change


def material(code):
    marker=' const targets161=rest.map(face=>Array.from({length:H},(_,r)=>{'
    return change(code,marker,""" // Internal tension must not translate the yarn's centre of mass.
 // Use trapezoidal station masses with half a cell on each free edge.
 for(const {shape} of terms161){
  const mean=(shape.reduce((sum,x)=>sum+x,0)-.5*(shape[0]+shape[W-1]))/(W-1);
  for(let i=0;i<W;i++)shape[i]-=mean;
 }
"""+marker)


if __name__=='__main__':
    code=material((room/'studio.js').read_text(encoding='utf8'))
    trial(code,'center250')
    trial(change(code,'turn163(draw154,.20);',''),'centerFree250')
