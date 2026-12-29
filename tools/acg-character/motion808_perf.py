"""Optimize only the main-thread work around the 807B solvers."""

from motion807_stage import once


def optimize(js, pilot=False):
    def change(a, b):
        nonlocal js
        if "item.bind.entries()" in a:
            assert js.count(a) == 2
            js = js.replace(a, b)
        else:
            js = once(js, a, b)

    # Reuse scratch within one call. Arithmetic, attribute reads and stores stay ordered.
    change(
        "for(const [i] of band.ids)out.copyAt(i,p,i);",
        "for(let k=0;k<band.ids.length;k++){const i=band.ids[k][0];out.copyAt(i,p,i)}",
    )
    change(
        """     for(const [i,{k,t}] of item.bind.entries()){
      const at=q=>tmp.fromBufferAttribute(q,k).lerp(up.fromBufferAttribute(q,k+7),t);
      const v=new V().fromBufferAttribute(src,i).sub(at(p)).add(at(dst));""",
        """     const v=new V();
     for(let i=0;i<item.bind.length;i++){
      const {k,t}=item.bind[i];
      v.fromBufferAttribute(src,i).sub(tmp.fromBufferAttribute(p,k).lerp(up.fromBufferAttribute(p,k+7),t))
       .add(tmp.fromBufferAttribute(dst,k).lerp(up.fromBufferAttribute(dst,k+7),t));""",
    )
    # Keep a 64-bit backing store in each hot accumulator. Re-zeroing a packed JS
    # array with integers can force repeated representation changes on the next blend.
    for name, anchor in [
        ("skin", "  function prepare375(m,i,target){"),
        ("blend", " function skin(piece,i){"),
        (
            "inv",
            " function pressure337(finish,prepared=false,snapshot=null,rays=null,staged=null){",
        ),
    ]:
        change(
            anchor,
            " "
            + name
            + ".elements=new Float64Array("
            + name
            + ".elements);\n"
            + anchor,
        )
    change(
        "  const matrices=new Map();\n  for(const t of targets){",
        "  const matrices=palettes808;\n  matrices.clear();\n  for(const t of targets){",
    )
    change(
        " function pressure337(finish,prepared=false,snapshot=null,rays=null,staged=null){",
        """ const palettes808=new Map(),pool808=new WeakMap();
 function pressure337(finish,prepared=false,snapshot=null,rays=null,staged=null){""",
    )
    change(
        "    bones=m.skeleton.bones.map((bone,i)=>new M().multiplyMatrices(bone.matrixWorld,m.skeleton.boneInverses[i]));",
        """    const sk=m.skeleton;
    bones=pool808.get(sk);
    if(!bones||bones.length!==sk.bones.length){
     bones=sk.bones.map(()=>new M());pool808.set(sk,bones);
    }
    for(let i=0;i<bones.length;i++)bones[i].multiplyMatrices(sk.bones[i].matrixWorld,sk.boneInverses[i]);""",
    )
    # Use the same field grid, refreshing every sample on every call.
    change(
        "function chest415(cloth,frame,cache,project95){\n const W=112,H=216,scale=200,field=new Float32Array(W*H),p=new THREE.Vector3();",
        """const fields808=new WeakMap();
function chest415(cloth,frame,cache,project95){
 const W=112,H=216,scale=200,p=new THREE.Vector3();
 let field=fields808.get(cloth);
 if(!field){field=new Float32Array(W*H);fields808.set(cloth,field)}
 else field.fill(0);""",
    )
    change("          restore.push([m,src]);", "          restore.push(m,src);")
    change(
        "        for (const [mesh,source] of restore) mesh.material = source;",
        "        for(let i=0;i<restore.length;i+=2)restore[i].material=restore[i+1];",
    )
    # A notification is a hint. A delayed promise must not block a frame for
    # which all exact tickets are already visible on an animation callback.
    change(
        "  try{pump(now)}finally{scheduled799=false}",
        """  try{pump(now)}finally{scheduled799=false}
  if(changed&&pending799&&mail806.size&&Atomics.waitAsync)arm808(current);""",
    )
    change(
        " let waiting806=null,presentedBetween806=false;",
        """ let waiting806=null,presentedBetween806=false;
 function arm808(v){
  const task=pending799;
  if(task===waiting806){
   for(const [flag,id] of mail806)if(Atomics.load(flag,0)===id)return true;
   return false;
  }
  const ready=ready806();
  if(!ready)return false;
  waiting806=task;
  ready.then(()=>{
   if(waiting806===task)waiting806=null;
   if(pending799!==task||v!==current||v!==views[0]||document.hidden||focus==='reference'||presentedBetween806)return;
   paint806(v);presentedBetween806=true;
  });
  return true;
 }""",
    )
    a = js.index("  if(changed&&pending799&&mail806.size&&Atomics.waitAsync){")
    b = js.index("  if(!delivered)paint806(v);", a)
    js = (
        js[:a]
        + "  if(changed&&pending799&&mail806.size&&Atomics.waitAsync&&arm808(v))return;\n"
        + js[b:]
    )
    if pilot:
        return js
    # Dynamic positions and normals are uploaded in full on each dirty draw.
    # Set the driver hint before the first upload only, never suppress an update.
    change(
        "const styled416=new WeakMap();",
        "const styled416=new WeakMap(), streams808=new WeakSet();",
    )
    change(
        " const prev=styled416.get(m),g=m.geometry,mat=m.material;",
        """ const prev=styled416.get(m),g=m.geometry,mat=m.material;
 if(!streams808.has(g)&&asset?.model.userData.rainProfile==='amemori_sumiha'){
  for(const a of [g.attributes.position,g.attributes.normal]){
   if(a?.isBufferAttribute&&a.usage===THREE.StaticDrawUsage&&a.version>0)a.setUsage(THREE.DynamicDrawUsage);
  }
  streams808.add(g);
 }""",
    )
    # Static classification has no dependence on the pose. Preserve the stock
    # path on other characters and after label, hierarchy or material changes.
    change(
        "    const original81=renderer.render.bind(renderer);",
        "    const original81=renderer.render.bind(renderer), surfaces808=new WeakMap();",
    )
    change(
        "          if(mode==='FABRIC'){",
        """          if(mode==='FABRIC'){
            const prior=surfaces808.get(m);
            if(prior&&prior.key===(m.userData.name||m.name)&&prior.mat===m.material&&prior.label===m.material.name)mode=prior.mode;
            else{""",
    )
    change(
        "            else if(/leather/i.test(n+' '+m.material.name))mode='HIDE';",
        """            else if(/leather/i.test(n+' '+m.material.name))mode='HIDE';
            surfaces808.set(m,{key:n,mat:m.material,label:m.material.name,mode});
            }""",
    )
    return js
