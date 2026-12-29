"""Bind after placement and project accessory dimensions after both draw paths."""
import survey314 as prior
from survey314 import base,control,change,wasm97,sys,digest,PieceProgress,probe
room=base.parent/'rain82cloth315'

def candidate():
    s=prior.candidate()
    hook='const press56=role==="amemori_sumiha"?skirt56(view,meshes,parts,cleanup):null;'
    s=change(s,hook,'')
    marker=' // Closed keeper around the cup, and bridges joining the bedroll bands to the stays.'
    s=change(s,marker,' '+hook+'\n'+marker)
    s=change(s,'  finishTrim();finishHardware();','  finishTrim();view.cloth86.finishHardware=finishHardware;')
    s=change(s,'    drawn=true;return;','    view.cloth86?.finishHardware?.();\n    drawn=true;return;')
    s=change(s,'   drawn=true;\n  },\n  dispose(){','   view.cloth86?.finishHardware?.();\n   drawn=true;\n  },\n  dispose(){')
    # Keep the original baseline geometry for dimensions before placement.
    s=change(s,'  normals94(g);g.computeBoundingSphere();m.geometry=g;',"""  if(m.userData.wardrobeSlot==='bottoms')g.userData.original315=src.attributes.position.array.slice();
  normals94(g);g.computeBoundingSphere();m.geometry=g;""")
    s=change(s,'m.geometry=geo;geo.userData.cut156=source.attributes.position;',"""m.geometry=geo;geo.userData.cut156=original.userData.original315?
    new THREE.BufferAttribute(original.userData.original315,3):source.attributes.position;""")
    s=change(s,'const item={t,p,cut,refs,part,width,tube,ribbon};','const item={t,p,cut:attached?geo.userData.cut156:cut,refs,part,width,tube,ribbon};')
    return s

def verify(stage=False):
    prior.verify(stage,room,candidate(),19115)

def inputs():
    d=control.inputs()
    d['served.json']['studio.js']=digest(room/'studio.js')
    return d

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:verify(True)
