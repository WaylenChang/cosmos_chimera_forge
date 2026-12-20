// Append to a staged Review33 studio only. Keep the source material intact
// for fitting, shared GLB primitives, and the original Style05 path.
document.addEventListener('DOMContentLoaded', () => {
  const control = document.createElement('select');
  control.id = 'paintPreview';
  control.setAttribute('aria-label', '角色渲染');
  control.add(new Option('渲染 · 手繪＋柔光', 'paint'));
  control.add(new Option('渲染 · 原版', 'base'));
  $('wardrobeTools').append(control);


  const strokes = `
    float dab(vec2 cell) {
      vec3 h = fract(cell.xyx*vec3(.1031,.1030,.0973));
      h += dot(h,h.yzx+33.33);
      return fract((h.x+h.y)*h.z)-.5;
    }
    float bristle(vec2 uv) {
      vec2 cell = floor(uv), f = smoothstep(vec2(.12),vec2(.88),fract(uv));
      return mix(mix(dab(cell),dab(cell+vec2(1.,0.)),f.x),
                 mix(dab(cell+vec2(0.,1.)),dab(cell+vec2(1.)),f.x),f.y);
    }
  `;
  const lighting = `
    vec3 Np = normalize(normal);
    vec3 Lp = normalize(mat3(viewMatrix)*vec3(-.76,.84,.54));
    #if NUM_DIR_LIGHTS > 0
      Lp = normalize(directionalLights[0].direction);
    #endif
    vec3 Vp = normalize(vViewPosition);
    float d = dot(Np,Lp);
    float edge = 1.-clamp(dot(Np,Vp),0.,1.);
    vec3 pigment = pow(max(diffuseColor.rgb,vec3(0.)),vec3(1./2.2));
    float value = dot(pigment,vec3(.24,.66,.10));
    vec3 paint;
    #ifdef PORCELAIN
      float tier = smoothstep(-.31,-.12,d);
      float soft = .78*tier+.22*smoothstep(-.65,.86,d);
      paint = pigment*mix(vec3(.84,.745,.775),vec3(.989,.965,.967),soft);
      paint += vec3(.024,.012,.015)*smoothstep(.16,.58,value);
      paint *= 1.-.105*smoothstep(.68,.99,edge);
    #else
      // Surface-space marks fade before they become subpixel.
      vec3 p = brushPosition;
      #ifdef LOCKS
        vec2 uv = vec2(atan(p.x,-p.z+.0001)*12.,p.y*32.);
        uv.x += 2.1*sin(uv.y*.63+uv.x*.06);
      #else
        vec2 uv = vec2(dot(p,vec3(104.,43.,-63.)),dot(p,vec3(-14.,28.,24.)));
      #endif
      #ifdef FABRIC
        float mark = .8*bristle(uv)+.48*bristle(uv*vec2(2.7,1.4))+.55*bristle(uv.yx*vec2(1.6,.21));
        mark *= 1.-smoothstep(.22,.95,length(fwidth(uv)));
      #else
        float wave = uv.x+1.4*sin(uv.y+.36*sin(uv.x*.73));
        float mark = (.58*sin(wave)+.26*sin(2.7*wave+uv.y)+.16*sin(5.3*wave))
                     *(1.-smoothstep(.3,1.6,length(fwidth(uv))));
      #endif
      float t = clamp(.43+.57*d+.047*mark,0.,1.);
      float block = .32*smoothstep(.13,.18,t)+.36*smoothstep(.43,.49,t)+.32*smoothstep(.79,.84,t);
      float level = mix(t,block,.68);
      paint = mix(vec3(value),pigment,.91)*mix(vec3(.54,.54,.59),vec3(1.12,1.09,1.06),level);
      paint += vec3(.031,.028,.034)+mark*(.031+.029*value);
      float shine = smoothstep(.5,.93,edge)*smoothstep(-.4,.78,d);
      #ifdef LOCKS
        paint *= .91+.105*smoothstep(.49,.55,t);
        float streak = abs(dot(Np,normalize(Lp+Vp))-.79+.044*mark);
        shine += (1.-smoothstep(.035,.105,streak))*(.55+.36*mark);
      #endif
      paint += (.159*shine+.066*(1.-roughnessFactor)*level)*mix(vec3(1.),pigment,.42);
      paint -= .138*smoothstep(.70,1.,value)*level;
      paint *= 1.-.24*smoothstep(.77,1.,edge);
    #endif
    outgoingLight = pow(max(paint,vec3(0.)),vec3(2.2))+totalEmissiveRadiance;
    gl_FragColor.rgb = outgoingLight;
  `;
  const cache = new Map();
  function variant(source, mode) {
    if (!source.isMeshStandardMaterial) return source;
    if (!cache.has(source)) cache.set(source,new Map());
    const variants = cache.get(source);
    if (!variants.has(mode)) {
      const mat = source.clone();
      mat.toneMapped = false;
      mat.customProgramCacheKey = () => 'paint-preview-'+mode;
      mat.onBeforeCompile = shader => {
        const varying = 'varying vec3 brushPosition;\n';
        shader.vertexShader = varying+shader.vertexShader.replace('#include <begin_vertex>',
          '#include <begin_vertex>\nbrushPosition = position;');
        shader.fragmentShader = '#define '+mode+'\n'+varying+strokes+shader.fragmentShader.replace(
          '#include <tonemapping_fragment>', lighting);
      };
      variants.set(mode,mat);
    }
    return variants.get(mode);
  }
  const clear = clearViews;
  clearViews = function(...args) {
    for (const group of cache.values()) for (const mat of group.values()) mat.dispose();
    cache.clear();
    return clear(...args);
  };
  const fit = window.fitFrame;
  window.fitFrame = function(...args) {
    window.fitFrame = fit;
    install();
    return fit(...args);
  };
  function install() {
    const draw = renderer.render.bind(renderer);
    renderer.render = function(scene,...args) {
      const active = currentKey?.endsWith(':astra_fit') && asset?.model.userData.singleSurface;
      control.hidden = !active;
      const view = active && views.find(v=>v.scene===scene);
      if (!view || control.value==='base') return draw(scene,...args);
      const restore = [];
      try {
        view.clone.traverseVisible(m => {
          if (!m.isMesh) return;
          if (view.studioProp) {
            for (let node=m;node;node=node.parent) if (node===view.studioProp) return;
          }
          const layer = m.userData.reviewLayer || m.parent?.userData.reviewLayer;
          const mode = layer==='hair' ? 'LOCKS' : layer==='body' ? 'PORCELAIN' : 'FABRIC';
          const src = m.material;
          restore.push([m,src]);
          m.material = Array.isArray(src) ? src.map(s=>variant(s,mode)) : variant(src,mode);
        });
        return draw(scene,...args);
      } finally {
        for (const [mesh,source] of restore) mesh.material = source;
      }
    };
  }
});

