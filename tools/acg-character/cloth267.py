"""Couple neighboring weft strains through an implicit elastic line solve."""
from cloth265 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change
from cloth262 import room as shoulder
from cloth199 import embed_kernel
from check236 import check
import sys
room=ROOT/'rain82cloth267'


def material(folder):
    code=(base/'studio.js').read_text(encoding='utf8')
    kernel=(base/'weave.c').read_text()
    marker='static void solve182(void){'
    kernel=change(kernel,marker,"""// Solve the linearized stretch of every individual weft edge. A shared
// vertex couples neighboring constraints. Project both endpoint gradients
// into the arm contact tangent and include the current predicted motion.
static void line267(int first){
 V left[W],right[W];
 double lower[W],inv[W],impulse[W];
 for(int c=1;c<W;c++){
  int i=first+c;
  V edge=sub(data.p[i],data.p[i-1]);
  double l=length(edge);
  V n=scale(edge,1/(l+1e-12));
  double rest=length(sub(pattern179[side][i],pattern179[side][i-1]));
  double error=rest-l-dot(n,sub(delta[i],delta[i-1]));
  left[c]=tangent182(scale(n,-1),i-1);
  right[c]=tangent182(n,i);
  double diagonal=dot(left[c],left[c])+dot(right[c],right[c])+.08;
  lower[c]=0;
  if(c>1){
   lower[c]=dot(left[c],right[c-1]);
   diagonal-=lower[c]*lower[c]*inv[c-1];
   error-=lower[c]*impulse[c-1];
  }
  inv[c]=1/diagonal;
  impulse[c]=error*inv[c];
 }
 for(int c=W-1;c>=1;c--){
  if(c<W-1)impulse[c]-=inv[c]*lower[c+1]*impulse[c+1];
  double step=impulse[c]*.25;
  int i=first+c;
  delta[i-1]=add(delta[i-1],scale(left[c],step));
  delta[i]=add(delta[i],scale(right[c],step));
 }
}
"""+marker)
    marker='  double work[W];'
    kernel=change(kernel,marker,'  for(int r=1;r<H-1;r++)line267(r*W);\n'+marker)
    return embed_kernel(base,folder,code,kernel,strip_debug=True)


def stage():
    assert digest(base/'studio.js')=='45a0db600b6d1e55c5b2f007396735053254a535d81e7abc060d8c073b767235'
    room.mkdir(exist_ok=True)
    publish(base,room,material(room),19065,19067)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        for f in (room,base):
            check(f,shoulder,'bend266',3,diagnostic=True,output='local267.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
