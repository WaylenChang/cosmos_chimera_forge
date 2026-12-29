"""Transfer the unconstrained tangent at the sleeve release, preserving segment length."""
from hold220 import material as angular
from hold218 import change,room,trial


def material(code):
    code=angular(code)
    code=change(code,' function wrap161(){',''' const free221=new V(),bound221=new V(),edge221=new V(),load221=new V();
 function wrap161(){''')
    return change(code,'     face[i].lerp(point161,1-released);','''     // Blend tangents at release. Blending positions differentiates the
     // weight as well, injecting a fold proportional to the contact offset.
     if(released>0&&r){
      edge221.subVectors(point161,bound221).normalize();
      load221.subVectors(face[i],free221).normalize();
      edge221.lerp(load221,released);
      if(edge221.lengthSq()<1e-12)edge221.copy(load221);
      const ds=cut160[f][i]-cut160[f][i-W];
      free221.copy(face[i]);
      face[i].copy(face[i-W]).add(edge221.setLength(ds));
     }else{
      free221.copy(face[i]);face[i].copy(point161);
     }
     bound221.copy(point161);''')


if __name__=='__main__':
    trial(material,room/'probe221',19020)
