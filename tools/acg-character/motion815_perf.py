"""Use a single continuous live clock, with private preparation on disposable actors."""

from motion807_stage import once, catalog, dumps


def optimize(js, tag):
    if tag not in ("815p", "815"):
        from motion815_kernel import install

        js = install(js)
        # Keep the original synchronous lane wake-up. The private 815P
        # trial was susceptible to delays on the worker event queue.
        js = once(js, "line.max=56;", "line.max=76;")
        js = once(js, "if(i===25&&v===views[0])", "if(i===29&&v===views[0])")
        if tag != "815b":
            # Same double-precision interpolation and dot-product order as
            # Vector3, without dispatch or temporary objects per vertex.
            i = js.index(" const [a,b,c,d]=nodes.map(n=>n.local)")
            j = js.index(" p.needsUpdate=true;", i)
            js = (
                js[:i]
                + """ const a=nodes[0].local,b=nodes[1].local,c=nodes[2].local,d=nodes[3].local;
 if(rest.itemSize!==3||p.itemSize!==3||rest.isInterleavedBufferAttribute||p.isInterleavedBufferAttribute)
  throw Error('Unexpected hair buffer layout');
 const dst=p.array,src=rest.array;
 for(let i=0,k=0,h=0;i<rest.count;i++,k+=6,h+=3){
  const l=table[k],f=table[k+1],w=weights[i];
  let x=a.x+(b.x-a.x)*f,y=a.y+(b.y-a.y)*f,z=a.z+(b.z-a.z)*f;
  x+=(c.x+(d.x-c.x)*f-x)*l;
  y+=(c.y+(d.y-c.y)*f-y)*l;
  z+=(c.z+(d.z-c.z)*f-z)*l;
  const nx=table[k+2],ny=table[k+3],nz=table[k+4];
  const pull=-w*table[k+5]*(x*nx+y*ny+z*nz);
  dst[h]=src[h]+x*w+nx*pull;
  dst[h+1]=src[h+1]+y*w+ny*pull;
  dst[h+2]=src[h+2]+z*w+nz*pull;
 }
"""
                + js[j:]
            )
        if tag in ("815d", "815e", "815f"):
            # Stage common control bindings and meshes without moving any
            # live joint or sampling a future simulation.
            js = once(
                js,
                "(sword_2h|axe_hammer_2h|axe_2h|spear_2h|ranged_line)_(idle|crouch|walk|run|front|sweep|block)$",
                "(sword_2h|axe_hammer_2h|axe_2h|spear_2h|ranged_line|dual|sword_shield_guard)_(idle|crouch|walk|run|front|sweep|block|rise|sneak|sneak_rise|dash|roll(_(left|right|backward|forward))?|jump_(left|right|backward)|sweep_[lr])$",
            )
            js = once(
                js,
                "     actor.mixer.clipAction(gesture805(actor,'sheathe',tool813));",
                """     const warmed815=new Set();
     for(const clip of actor.readyKits810.keys()){
      const tool=equipment805[clip.name],key=tool.right+'/'+tool.left;
      if(warmed815.has(key))continue;
      warmed815.add(key);
      for(const kind of ['draw','sheathe'])actor.mixer.clipAction(gesture805(actor,kind,tool));
     }
     actor.mixer.clipAction(gesture805(actor,'sheathe',tool813));""",
            )
        if tag in ("815e", "815f"):
            js = project(js)
        if tag == "815e":
            js = once(
                js,
                "    boot.bound=performance.now();",
                """    // Complete program ownership and retire temporary materials before
    // unlocking controls. The live actor is still at its sole zero step.
    renderer.compile(actor.scene,actor.camera);
    for(const material of boot.rebind812||[])material.dispose();
    delete boot.rebind812;
    boot.bound=performance.now();""",
            )
            js = once(
                js,
                "  const prev=action794.dataset.stem;",
                """  const prev=action794.dataset.stem;
  if(prev===stem&&weapon803.value===stem)return;""",
            )
        if tag == "815f":
            # Leave a short wake-up allowance without keeping the browser
            # queue busy for a millisecond before each transport deadline.
            js = once(
                js,
                "if(rest>1.1)Atomics.wait(latch,0,0,rest-1.1);",
                "if(rest>.27)Atomics.wait(latch,0,0,rest-.27);",
            )
            js = once(
                js, "else if(sleeper813&&wait>1.2)", "else if(sleeper813&&wait>.36)"
            )
            js = once(
                js,
                "  const prev=action794.dataset.stem;",
                """  const prev=action794.dataset.stem;
  if(prev===stem&&weapon803.value===stem)return;""",
            )
        return js
    # A waitAsync ticket yields the worker event loop while there is no input.
    # This lets the worker finish idle maintenance between jobs. The ticket and
    # flag are private to this mount. Recheck the exact state after each wake.
    i, j, lanes = catalog(js, "workerSource415")
    for k, code in lanes.items():
        code = once(
            code,
            "self.onmessage=({data:{config,flag,input}})=>{",
            "self.onmessage=async({data:{config,flag,input}})=>{",
        )
        code = once(
            code,
            "    Atomics.wait(flag,0,state);",
            """    if(!Atomics.waitAsync){Atomics.wait(flag,0,state);continue}
    const sleep=Atomics.waitAsync(flag,0,state);
    if(sleep.async)await sleep.value;""",
        )
        # Keep per-mount solver state separate across shutdown and rebind.
        code = once(
            code, "  run415=mount415(config);", "  const run415=mount415(config);"
        )
        lanes[k] = code
    js = js[:i] + dumps(lanes) + js[j:]
    # Avoid a separate timer and promise for every timed wait, but retain a
    # single bounded timeout per outstanding batch and the existing commit check.
    js = once(
        js,
        "const ticket=Atomics.waitAsync(flag,0,id,10000);",
        "const ticket=Atomics.waitAsync(flag,0,id);",
    )
    js = once(
        js,
        " return jobs.length?Promise.all(jobs):null;",
        """ if(!jobs.length)return null;
 let watchdog;
 const expiry=new Promise(resolve=>{watchdog=setTimeout(resolve,10000)});
 return Promise.race([Promise.all(jobs),expiry]).finally(()=>clearTimeout(watchdog));""",
    )
    # Let the browser retire parsed GLB objects and temporary views before
    # making a new live actor. This never advances or reuses its solver state.
    js = once(js, "line.max=56;", "line.max=100;")
    js = once(js, "if(i===25&&v===views[0])", "if(i===39&&v===views[0])")
    js = once(
        js,
        "    boot.paintRequested=performance.now();",
        """    await new Promise(done=>setTimeout(done,350));
    boot.paintRequested=performance.now();""",
    )
    return js


def project(js):
    # Apply all four original influences in order. Keep the homogeneous
    # coordinate division even for nearly affine bone matrices.
    def skin(s):
        i = s.index("function project95(mesh,cache)")
        a = s.index(" const local=new THREE.Vector3(),part=new THREE.Vector3();", i)
        b = s.index("  return out.applyMatrix4(mesh.bindMatrixInverse);", a)
        assert b - i < 900
        return (
            s[:a]
            + """ const point815=new THREE.Vector3();
 return (i,out)=>{
  const {x,y,z}=point815.fromBufferAttribute(position,i).applyMatrix4(mesh.bindMatrix);
  let a=0,b=0,c=0;
  for(let j=i*4;j<i*4+4;j++){
   const weight=w[j];if(!weight)continue;
   const id=ids[j],bone=bones[id]??=new THREE.Matrix4().multiplyMatrices(sk.bones[id].matrixWorld,sk.boneInverses[id]);
   const e=bone.elements;
   const scale=1/(e[3]*x+e[7]*y+e[11]*z+e[15]);
   a+=(e[0]*x+e[4]*y+e[8]*z+e[12])*scale*weight;
   b+=(e[1]*x+e[5]*y+e[9]*z+e[13])*scale*weight;
   c+=(e[2]*x+e[6]*y+e[10]*z+e[14])*scale*weight;
  }
  out.set(a,b,c);
"""
            + s[b:]
        )

    i, j, lanes = catalog(js, "workerSource415")
    suffix = skin(js[j:])
    return js[:i] + dumps({k: skin(source) for k, source in lanes.items()}) + suffix
