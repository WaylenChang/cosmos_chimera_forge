// Fitting units are stable through skinning, remounts and physical scaling.
#ifdef ROLE_roen
  const vec4 eye = vec4(.03648,1.53388,.0108,.0114);
  const vec2 cheek = vec2(.0504,1.512);
  const vec3 reflection = vec3(.70,.76,1.);
  const vec3 lockLight = vec3(1.,.80,.68);
#elif defined(ROLE_yeh_chengxi)
  const vec4 eye = vec4(.0424,1.51838,.01193,.01332);
  const vec2 cheek = vec2(.0596,1.491);
  const vec3 reflection = vec3(1.,.72,.21);
  const vec3 lockLight = vec3(.92,.64,.56);
#else
  const vec4 eye = vec4(.040125,1.51111,.01191,.01311);
  const vec2 cheek = vec2(.050,1.486);
  const vec3 reflection = vec3(1.,.45,.27);
  const vec3 lockLight = vec3(.95,.65,.85);
#endif
vec3 emission = totalEmissiveRadiance;
#if defined(PORCELAIN) || defined(YEH_SKIN)
  // Retain authored catchlights. Shade the top and pool light in the lower iris.
  vec2 face = vec2(abs(brushPosition.x),brushPosition.y);
  vec2 q = (face-eye.xy)/eye.zw;
  float front = smoothstep(.048,.074,brushPosition.z);
  float ring = length(q);
  float iris = front*(1.-smoothstep(.87,1.07,ring))*(1.-smoothstep(.69,.92,value));
  float crescent = smoothstep(.28,.60,-q.y)*(1.-smoothstep(.72,.99,ring));
  paint *= 1.-.28*iris*smoothstep(-.22,.64,q.y);
  paint += reflection*.22*iris*crescent*smoothstep(.16,.39,value);
  vec2 blush = (face-cheek)/vec2(.025,.013);
  float skin = smoothstep(.56,.78,value)*smoothstep(.035,.15,pigment.r-pigment.b);
  float warmth = exp(-dot(blush,blush))*front*skin;
  paint = mix(paint,vec3(.98,.42,.42),.22*warmth);
  // A soft under-fringe half-tone on the forehead, clear of lashes and nose.
  float veil = front*skin*smoothstep(.009,.029,face.y-eye.y)
               *(1.-smoothstep(.048,.087,face.y-eye.y));
  paint *= 1.-veil*vec3(.03,.118,.105);
  emission *= mix(.63,.30,iris);
#elif defined(LOCKS)
  // Keep highlight ribbons broken across locks and anchored in rest space.
  float height = p.y-eye.y;
  float arc = height+.20*abs(p.x)+.008*mark;
  float band = 1.-smoothstep(.004,.023,abs(arc-.080));
  float light = smoothstep(-.34,.71,d);
  float ribbon = band*light*smoothstep(-.60,.37,mark);
  float rim = smoothstep(.43,.89,edge)*smoothstep(.05,.69,d);
  float dark = 1.-smoothstep(.50,.92,value);
  paint = mix(paint,pigment*vec3(.64,.59,.75),.30*(1.-light)*dark);
  paint *= mix(vec3(.83,.78,.87),vec3(1.03,1.,1.),light);
  paint += lockLight*(.15*ribbon+.114*rim)*(.36+.64*dark);
  emission *= .24;
#else
  // Soft cool folds, narrow edge lights on hard surfaces. Preserve luminous LEDs.
  float ivory = smoothstep(.61,.93,value);
  paint *= mix(vec3(.85,.84,.94),vec3(1.01,.999,.992),level);
  paint = mix(paint,pigment*vec3(.65,.61,.76),.19*ivory*(1.-level));
  #ifdef HARDWARE
    paint += vec3(.13,.104,.071)*smoothstep(.77,.94,edge)*smoothstep(-.21,.62,d);
  #endif
  float glow = smoothstep(.38,.62,max(emission.r,max(emission.g,emission.b)));
  emission *= mix(.22,1.,glow);
#endif
outgoingLight = pow(max(paint,vec3(0.)),vec3(2.2))+emission;
