// Work in the original cloth solver's units. The GLB and rendered world use metres.
(() => {
 const parse = THREE.GLTFLoader.prototype.parse;
 THREE.GLTFLoader.prototype.parse = function(...args) {
  this.register(parser => {
   const doc = parser.json;
   const k = doc.scenes?.[0]?.extras?.metresPerFitUnit;
   if (k) {
    const ids = new Set();
    for (const mesh of doc.meshes) for (const p of mesh.primitives) {
     ids.add(p.attributes.POSITION);
     for (const target of p.targets || []) ids.add(target.POSITION);
    }
    for (const clip of doc.animations) for (const ch of clip.channels)
     if (ch.target.path === 'translation') ids.add(clip.samplers[ch.sampler].output);
    for (const node of doc.nodes) if (node.translation)
     node.translation = node.translation.map(x => x/k);
    const ibm = doc.skins[0].inverseBindMatrices;
    const load = parser.loadAccessor.bind(parser);
    parser.loadAccessor = async i => {
     const attr = await load(i);
     if (i === ibm || ids.has(i)) {
      const v = attr.array;
      if (i === ibm) {
       for (let j=12;j<v.length;j+=16) for (let d=0;d<3;d++) v[j+d] /= k;
      } else {
       for (let j=0;j<v.length;j++) v[j] /= k;
      }
     }
     return attr;
    };
    for (const i of ids) for (const key of ['min','max']) {
     const a = doc.accessors[i];
     if (a[key]) a[key] = a[key].map(x => x/k);
    }
   }
   return {name:'FittingUnits1229'};
  });
  return parse.apply(this,args);
 };
 document.addEventListener('DOMContentLoaded', () => {
  const fit = window.fitFrame;
  window.fitFrame = function(view,time) {
   const k = view.clone.userData.metresPerFitUnit;
   if (!k) return fit(view,time);
   view.clone.scale.setScalar(1);
   view.clone.updateMatrixWorld(true);
   try { return fit(view,time); }
   finally {
    view.clone.scale.setScalar(k);
    view.clone.updateMatrixWorld(true);
   }
  };
 });
})();
