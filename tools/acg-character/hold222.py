"""Resolve the short sleeve around the upper arm using the local suspended seam."""
from hold220 import material as angular
from hold218 import change,room,trial


def material(code):
    code=angular(code)
    return change(code,'   down161.copy(tangent161).multiplyScalar(Math.cos(safe)).addScaledVector(across,Math.sin(safe));','''   // On the short tube the moving material seam determines the winding.
   // Its local load fades near the elbow where both limbs constrain contact.
   const localX=field[c].dot(tangent161),localY=field[c].dot(across);
   const local=Math.atan2(localY,localX);
   const delta=local-safe;
   const weight222=smooth26(0,2*radius,-station)*smooth26(.01,radius,Math.hypot(localX,localY));
   const angle222=safe+weight222*Math.atan2(Math.sin(delta),Math.cos(delta));
   down161.copy(tangent161).multiplyScalar(Math.cos(angle222)).addScaledVector(across,Math.sin(angle222));''')


if __name__=='__main__':
    trial(material,room/'probe222',19020)
