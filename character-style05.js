"use strict";
// Three r128, after skinning, normal maps and authored base/vertex colors.
// Keep the alpha pipeline (including alphaTest and premultiplication) intact.
window.CharacterStyle05 = (() => {
  const installed = new WeakMap(), variants = new WeakMap();
  // Keep the authored albedo and shape language. Palette controls reflected light only.
  const rimPalette = {
    roen: [[.16,.23,.27],[.30,.29,.25],.34],
    yeh_chengxi: [[.12,.29,.36],[.44,.30,.16],.64],
    amemori_sumiha: [[.21,.16,.24],[.35,.23,.15],.44],
    neutral: [[.19,.23,.28],[.32,.27,.23],.48]
  };
  const fragment = `
    vec3 n05 = normalize(normal);
    vec3 l05 = normalize(mat3(viewMatrix)*vec3(-.76,.84,.54));
    #if NUM_DIR_LIGHTS > 0
      l05 = normalize(directionalLights[0].direction);
    #endif
    vec3 v05 = normalize(vViewPosition);
    float rim05 = 1.0-clamp(dot(n05,v05),0.,1.);
    float sun05 = dot(n05,l05);
    float side05 = dot(n05,normalize(cross(l05,vec3(0.,1.,.001))));
    vec3 base05 = pow(max(diffuseColor.rgb,vec3(0.)),vec3(.454545));
    float lum05 = dot(base05,vec3(.24,.66,.10));
    float light05 = clamp(.38+.63*sun05,0.,1.);
    vec3 paint05;
    #ifdef STYLE05_FACE
      float tier05 = mix(smoothstep(.23,.31,light05),min(1.,light05*1.45),.28);
      paint05 = mix(vec3(lum05),base05,1.12)*mix(vec3(.82,.64,.84),vec3(1.08,1.045,1.045),tier05);
      paint05 += vec3(.026,.018,.055)*smoothstep(.04,.25,lum05);
      #ifdef STYLE05_SKIN
        float cheek05 = smoothstep(.06,.62,rim05+.35*max(0.,-n05.y));
        paint05 += vec3(.042,.036,.035)+mix(vec3(-.105,.005,.13),vec3(.087,.017,-.056),smoothstep(-.28,.42,sun05))*warmth05*(.19+.72*cheek05);
      #endif
    #else
      // Rest coordinates stay attached to the surface as the camera moves.
      vec3 p05 = rest05 * mix(1.,.62,roughnessFactor);
      float grain05 = sin(dot(p05,vec3(225.,412.,177.))+2.8*sin(dot(p05,vec3(62.,-131.,49.))));
      float stroke05 = .52*grain05+.29*sin(dot(p05,vec3(-187.,94.,124.))+grain05)+.19*sin(dot(p05,vec3(627.,511.,-97.)));
      stroke05 *= 1.-.63*smoothstep(.15,.38,base05.r-base05.b);
      stroke05 *= 1.-smoothstep(.5,2.8,length(fwidth(p05))*300.);
      float tone05 = clamp(light05+.029*stroke05,0.,1.);
      float bands05 = floor(tone05*5.+.5)/5.;
      float level05 = mix(tone05,bands05,.57);
      paint05 = mix(vec3(lum05),base05,1.15)*mix(mix(vec3(.45,.46,.52),vec3(.39,.42,.65),warmth05),mix(vec3(1.14,1.09,1.035),vec3(1.30,1.075,.90),warmth05),level05);
      paint05 += vec3(.025,.012,.058)+stroke05*.012;
      float edge05 = smoothstep(.19,.92,rim05);
      paint05 += edge05*mix(shadeRim05,sunRim05,smoothstep(-.25,.25,sun05+.18*side05));
      paint05 += smoothstep(.82,1.,tone05)*vec3(.11,.071,.04)*(1.-.6*roughnessFactor);
    #endif
    paint05 *= 1.-.28*smoothstep(.78,1.,rim05);
    outgoingLight = pow(max(paint05,vec3(0.)),vec3(2.2)) + totalEmissiveRadiance
      + .34*(reflectedLight.directSpecular+reflectedLight.indirectSpecular);
  `;
  function classify(mesh, material) {
    const node = [mesh.name,mesh.parent?.name,mesh.geometry.name].join(" ").replace(/_/g," ");
    const name = material.name.replace(/_/g," ");
    if (/eyelid|eyebrow|brow\b|eye pigment|iris|pupil|teeth|lip\b|mouth|tongue|oral cavity/i.test(name+" "+node)) return "feature";
    if (/\b(?:head|face)(?:\d+|\b)/i.test(node) && !/hair|cap\b|hat\b|ear\b|strand|helmet|headphone/i.test(name+" "+node))
      return /skin|face|complexion/i.test(name) ? "skin" : "feature";
    return /skin - head|face skin/i.test(name) ? "skin" : "body";
  }
  function apply(mesh, subject="") {
    const role=Object.keys(rimPalette).find(id=>subject==="chr_protagonist_"+id) || "neutral";
    if (!mesh.isMesh) return;
    if (!Array.isArray(mesh.material)) tailor(mesh);
    function prepare(source) {
      if (!source?.isMeshStandardMaterial) return source;
      const mode = classify(mesh,source), key = role + "/" + mode;
      if (installed.get(source) === key) return source;
      // Some GLBs share one skin material between the head, neck and hands.
      let material=source;
      if (installed.has(source)) {
        if (!variants.has(source)) variants.set(source,new Map());
        const cache=variants.get(source);
        if (cache.has(key)) return cache.get(key);
        material=source.clone();
        cache.set(key,material);
      }
      installed.set(material,key);
      material.toneMapped = false;
      const cached=!!mesh.geometry.attributes.styleRest;
      material.customProgramCacheKey = () => "character05-" + key + (cached ? "-surface" : "");
      material.onBeforeCompile = shader => {
        const flags = mode === "body" ? "" : "#define STYLE05_FACE\n" + (mode === "skin" ? "#define STYLE05_SKIN\n" : "");
        shader.vertexShader = (cached ? "attribute vec3 styleRest;\n" : "") + "varying vec3 rest05;\n" + shader.vertexShader.replace(
          "#include <begin_vertex>", "#include <begin_vertex>\nrest05 = "+(cached ? "styleRest" : "position")+";");
        const [shade,sun,warmth]=rimPalette[role];
        shader.uniforms.shadeRim05={value:new THREE.Vector3(...shade)};
        shader.uniforms.sunRim05={value:new THREE.Vector3(...sun)};
        shader.uniforms.warmth05={value:warmth};
        shader.fragmentShader = flags + "uniform vec3 shadeRim05,sunRim05; uniform float warmth05; varying vec3 rest05;\n" + shader.fragmentShader.replace(
          "#include <tonemapping_fragment>", fragment + "\ngl_FragColor.rgb = outgoingLight;");
      };
      material.needsUpdate = true;
      return material;
    }
    if (Array.isArray(mesh.material)) mesh.material = mesh.material.map(prepare);
    else mesh.material = prepare(mesh.material);
  }
  // Yeh's woven shirt has duplicate vertices at UV seams. Smooth the seam as
  // one ring, without altering the stored simulation or the sleeve cuff.
  const patterns = new WeakMap();
  function shoulderPattern(base) {
    if (patterns.has(base)) return patterns.get(base);
    const p=base.attributes.position, index=base.index;
    const ids=base.attributes._surface;
    const rings=new Map(), vertices=[];
    for (let i=0;i<p.count;i++) {
      const id=ids ? ids.getX(i) : [p.getX(i),p.getY(i),p.getZ(i)].map(x=>Math.round(x*100000)).join(",");
      if (!rings.has(id)) rings.set(id,{i,adjacent:new Set(),copies:[]});
      const ring=rings.get(id);
      ring.copies.push(i);
      vertices.push(ring);
    }
    for (let i=0;i<index.count;i+=3) {
      for (let j=0;j<3;j++) {
        const a=vertices[index.getX(i+j)], b=vertices[index.getX(i+(j+1)%3)];
        if (a!==b) { a.adjacent.add(b.i); b.adjacent.add(a.i); }
      }
    }
    const region=[];
    for (const ring of rings.values()) {
      const x=Math.abs(p.getX(ring.i)), y=p.getY(ring.i);
      const smooth=THREE.MathUtils.smoothstep;
      const weight=smooth(x,.085,.135)*(1-smooth(x,.205,.256))*smooth(y,1.204,1.257);
      if (weight>0 && ring.adjacent.size>=2)
        region.push({...ring,adjacent:[...ring.adjacent],weight});
    }
    patterns.set(base,region);
    return region;
  }
  function relaxShoulder(base,draw) {
    const pos=draw.attributes.position, region=shoulderPattern(base);
    const a=new THREE.Vector3(), d=new THREE.Vector3(), v=new THREE.Vector3();
    const changes=new Float32Array(3*region.length);
    for (let pass=0;pass<4;pass++) {
      for (let j=0;j<region.length;j++) {
        const {i,adjacent,weight}=region[j];
        a.fromBufferAttribute(pos,i);
        d.set(0,0,0);
        for (const n of adjacent) d.add(v.fromBufferAttribute(pos,n));
        d.divideScalar(adjacent.length).sub(a).multiplyScalar(.52*weight).clampLength(0,.0018);
        a.add(d).toArray(changes,j*3);
      }
      for (let j=0;j<region.length;j++) {
        a.fromArray(changes,j*3);
        for (const i of region[j].copies) pos.setXYZ(i,a.x,a.y,a.z);
      }
    }
    pos.needsUpdate=true;
  }
  function isYehShirt(mesh,base) {
    return !!base.index && !!base.attributes._surface &&
      /^(?:[LR]_RolledSleeve|Bodice)(?:$|[ ._])/i.test(mesh.material.name) &&
      /(?:RolledSleeve|Bodice)/.test(mesh.name+" "+mesh.parent?.name);
  }
  const tailored = new WeakSet();
  function tailor(mesh) {
    const base=mesh.geometry;
    if (tailored.has(base) || !isYehShirt(mesh,base)) return;
    relaxShoulder(base,base);
    base.computeVertexNormals();
    tailored.add(base);
  }
  return {apply,classify,relaxShoulder,isYehShirt};
})();
