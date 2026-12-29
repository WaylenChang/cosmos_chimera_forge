// Classification only depends on the role, material, asset names and geometry.
// Keep the real shader installer for every first draw or change of ownership.
const styled416=new WeakMap();
function style416(m){
 if(!m.isMesh)return;
 const prev=styled416.get(m),g=m.geometry,mat=m.material;
 if(Array.isArray(mat)||!mat){
  styled416.delete(m);
  return CharacterStyle05.apply(m,selectedSubject);
 }
 if(prev&&prev.subject===selectedSubject&&prev.g===g&&prev.mat===mat&&
    prev.name===m.name&&prev.parent===m.parent?.name&&prev.surface===g.attributes.styleRest&&
    prev.geometry===g.name&&prev.label===mat.name&&prev.version===mat.version)return;
 CharacterStyle05.apply(m,selectedSubject);
 styled416.set(m,{subject:selectedSubject,g,mat:m.material,name:m.name,parent:m.parent?.name,
  surface:g.attributes.styleRest,geometry:g.name,label:m.material.name,version:m.material.version});
}
