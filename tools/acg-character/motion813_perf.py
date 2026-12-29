"""Prepare on first load and give the fixed clock an early wake-up without sampling ahead."""

from motion807_stage import once


def optimize(js, ui, tag):
    # Avoid a new program variant for the unskinned leather and brass
    # keepers on first exchange. Bind on the disposable view only.
    js = once(
        js,
        "   for(let i=0;i<line.max;i++){",
        """   if(window.armed803?.menu[v.clip.name]){
    const material=new THREE.MeshStandardMaterial({color:0x543331,roughness:.87});
    const keeper=new THREE.Mesh(new THREE.BoxGeometry(.021,.045,.053),material);
    keeper.frustumCulled=false;keeper.position.set(0,-100,0);
    v.scene.add(keeper);
    boot.rack813={keeper,material};
   }
   for(let i=0;i<line.max;i++){""",
    )
    js = once(
        js,
        "   if(views[0]===v){\n    boot.rebind812=[];",
        """   if(boot.rack813){
    const {keeper}=boot.rack813;
    v.scene.remove(keeper);keeper.geometry.dispose();
    delete boot.rack813.keeper;
   }
   if(views[0]===v){
    boot.rebind812=[];""",
    )
    js = once(
        js,
        "   renderer.render(v.scene,v.camera);\n   stats.paints++;",
        """   renderer.render(v.scene,v.camera);
   if(v.rack806&&boot.rack813&&boot.phase==='ready'){
    boot.rack813.material.dispose();
    delete boot.rack813;
   }
   stats.paints++;""",
    )
    js = once(
        js,
        "    boot.bound=performance.now();",
        """    const tool813=equipment805[actor.clip.name];
    if(tool813&&window.armed803?.menu[actor.clip.name]){
     actor.mixer.clipAction(gesture805(actor,'sheathe',tool813));
    }
    boot.bound=performance.now();""",
    )
    if tag in {"813b", "813c", "813d"}:
        from motion813_pulse import pulse, follow

        if tag in {"813c", "813d"}:
            from motion813_bind import bind

            js = bind(js)
        js = pulse(follow(js))
        if tag == "813d":
            from motion813_deliver import deliver

            js = deliver(js)
        return js, ui
    # The released timer only rechecks wall time. A late paint still requires
    # a complete drain by the original pending380 path.
    js = once(
        js,
        "else if(wait<4.5&&globalThis.scheduler?.postTask){",
        "else if(globalThis.scheduler?.postTask){",
    )
    js = once(
        js,
        "priority:'user-visible',delay:Math.min(34,wait)",
        "priority:'user-blocking',delay:Math.min(34,wait>2?wait-1.25:wait)",
    )
    return js, ui
