"""Apply area-weighted inverse masses consistently to particle constraints."""
from hold220 import material as angular
from hold218 import change,room,trial
from pathlib import Path


def material(code):
    code=angular(code)
    marker=' const a=new V(),b=new V(),d=new V(),u=new V(),air=new V(),wind=new V();'
    code=change(code,marker,Path(__file__).with_name('area223.js').read_text()+marker)
    for old,new in [
      ('a.x.addScaledVector(delta,scale);','a.x.addScaledVector(delta,scale*(a.inv??1));'),
      ('b.x.addScaledVector(delta,-scale);','b.x.addScaledVector(delta,-scale*(b.inv??1));'),
      ('e.off=prev?-e.dir.dot(prev.dir):0;', 'e.off=prev?-e.a.inv*e.dir.dot(prev.dir):0;'),
      ('const diag=e.a.pin||e.b.pin?1:2;', 'const diag=e.a.inv+e.b.inv;'),
      ('e.a.x.addScaledVector(e.dir,-e.x);','e.a.x.addScaledVector(e.dir,-e.a.inv*e.x);'),
      ('e.b.x.addScaledVector(e.dir,e.x);','e.b.x.addScaledVector(e.dir,e.b.inv*e.x);'),
      ('front.x.sub(correction);back.x.add(correction);','''const impulse=2/(front.inv+back.inv);
   front.x.addScaledVector(correction,-front.inv*impulse);
   back.x.addScaledVector(correction,back.inv*impulse);'''),
      ('correction.subVectors(mid,correction).multiplyScalar(a.pin||b.pin?2:1);','correction.subVectors(mid,correction).multiplyScalar(2/(a.inv+b.inv));'),
      ('if(!a.pin)a.x.add(correction);','if(!a.pin)a.x.addScaledVector(correction,a.inv);'),
      ('if(!b.pin)b.x.add(correction);','if(!b.pin)b.x.addScaledVector(correction,b.inv);'),
    ]:
        code=change(code,old,new)
    for q in 'abd':
        code=change(code,f'({q}.pin?0:g{q}220.lengthSq())',f'{q}.inv*g{q}220.lengthSq()')
        code=change(code,f'g{q}220,lambda);',f'g{q}220,lambda*{q}.inv);')
    return change(code,'Math.sqrt(weight));','Math.sqrt(weight*Math.max(a.inv,b.inv,d.inv)));')


if __name__=='__main__':
    trial(material,room/'probe223',19020)
