"use strict";
(() => {
  // Local pitch offsets for the three reviewed Batch39 takes. Keep the
  // original head turns and nods, including at the loop boundary.
  const gazePitch = new Map([
    ["c103bec39bedbd85383fa92ccc2722735107895bc84fd153f1d0c0f58fded6c0", [-25, 0]],
    ["b2aac53e53cf3bf02a87c12a0494fe36ca1aa4fbeb597e0b8ea32c601382c7e7", [-32, -12]],
    ["d54d5c782b58cff9d68eb4002b05336f165f3f89b8d19360cc43c91589ed9a85", [-27, -24]]
  ]);
  // Source rotations are global bind deltas. Resolve through the actual
  // recipient hierarchy, including unanimated intermediates and wrist axes.
  function retarget(model, item, buffer) {
    const Q = THREE.Quaternion, n = item.frames, data = new Float32Array(buffer);
    const stride = 4 + 4 * item.bones.length;
    if (data.length !== n * stride) throw Error("骨架資料長度不符");
    const times = new Float32Array(n), xyz = new Float32Array(n * 3);
    const tracks = [], delta = new Q(), inverse = new Q();
    const hips = model.getObjectByName("Hips");
    const rest = hips.position;
    for (let i=0; i<n; i++) {
      const at = i*stride;
      times[i] = data[at];
      xyz.set([rest.x+data[at+1]*rest.y, data[at+2]*rest.y, rest.z+data[at+3]*rest.y], i*3);
    }
    tracks.push(new THREE.VectorKeyframeTrack("Hips.position",times,xyz));
    const pitch = model.userData.rainProfile === "amemori_sumiha" && gazePitch.get(item.key);
    const columns = new Map(item.bones.map((name,i)=>[name,4+i*4]));
    const bind = new Map([[model,new Q()]]);
    function orientation(node) {
      if (!bind.has(node)) bind.set(node,orientation(node.parent).clone().multiply(node.quaternion));
      return bind.get(node);
    }
    for (const [name,col] of columns) {
      const node = model.getObjectByName(name);
      if (!node) {
        if (name.startsWith("Socket_")) continue;
        throw Error("缺少角色骨骼 " + name);
      }
      let parent = node.parent;
      while (parent !== model && !columns.has(parent.name)) parent = parent.parent;
      const pc = columns.get(parent.name);
      const left = orientation(node.parent).clone().invert(), right = orientation(node);
      const degrees = pitch && (name === "Neck" ? pitch[0] : name === "Head" ? pitch[1] : 0);
      const offset = degrees && new Q().setFromAxisAngle(new THREE.Vector3(1,0,0), degrees*Math.PI/180);
      const values = new Float32Array(n*4);
      for (let i=0; i<n; i++) {
        delta.fromArray(data,i*stride+col);
        if (pc) delta.premultiply(inverse.fromArray(data,i*stride+pc).invert());
        delta.premultiply(left).multiply(right).normalize();
        if (offset) delta.multiply(offset);
        delta.toArray(values,i*4);
      }
      tracks.push(new THREE.QuaternionKeyframeTrack(name+".quaternion",times,values));
    }
    const clip = new THREE.AnimationClip(item.label,-1,tracks);
    clip.fixedPose = !tracks.some(track => {
      const size = track.getValueSize();
      return track.values.some((v,i)=>Math.abs(v-track.values[i%size])>1e-5);
    });
    return clip;
  }

  if (typeof document === "undefined") { module.exports=retarget; return; }
  function installIcons(ui, rows, controls) {
    const root=$("roomPanel0"), panel=$("clipButtons39");
    const basic={walk:"chr_walk",run:"chr_run",roll:"chr_roll_dodge",rollIdle:"chr_roll_to_standing_idle",
      jump:"chr_jump",squat:"chr_crouch_exit",idle:"chr_idle"};
    const actions=new Map(), chosen=new Map();
    const score=r=>(r.path.startsWith("v5_0_unified")?10000:0)+(/_combined/.test(r.path)?1000:0)+
      (r.path.endsWith(".glb")?100:0)+(Number(r.group.split(" ")[1])||0);
    for(const row of rows){
      const name=row.path.split("/").pop().replace(/\.(glb|bvh)$/,"").replace(/ \(\d+\)$/,"").replace(/_(body|combined|skeleton)$/,"");
      if(!/^chr_[a-z0-9_]+$/.test(name)) throw Error("動作 ID 格式錯誤 "+name);
      row.action=name;
      if(!actions.has(name)) actions.set(name,[]);
      actions.get(name).push(row);
    }
    for(const [id,versions] of actions){
      versions.sort((a,b)=>score(b)-score(a));
      chosen.set(id,versions[0]);
    }
    const css=document.createElement("style");
    css.textContent=`
      #rack [data-drive-id][aria-disabled=true]{opacity:.29;filter:grayscale(1);cursor:not-allowed}
      #rack [data-drive-id][hidden],#rack #clipButtons39 section[hidden]{display:none!important}
      #rack #clipButtons39 .group{gap:5px}
      #rack #clipButtons39 h3{display:flex;justify-content:space-between;cursor:pointer}
      #rack #clipButtons39 h3::after{content:attr(data-count);font:12px system-ui;color:#96bcbb}
      #rack #clipButtons39 section.fold .group{display:none}
      #rack #driveVersions{width:100%;min-width:0}
      #rack #driveLibrary summary{cursor:pointer;font-size:12px;color:#aad6d7}
      #rack #driveLibrary [role=status]{max-height:54px;overflow:auto}
      #rack #clipButtons39 .driveCaption{display:block;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font:10px system-ui}
      #rack #clipButtons39 button.driveExtra{width:57px;height:49px;grid-template-rows:26px 15px;padding:3px}
      #rack #clipButtons39 button.driveExtra .action-phase{bottom:17px}
    `;
    document.head.append(css);
    const picker=document.createElement("select");
    picker.id="driveVersions";picker.setAttribute("aria-label","目前動作的骨架版本");
    const library=$("driveLibrary"), details=document.createElement("details");
    details.innerHTML="<summary>全部來源與批次</summary>";
    details.append($("driveGroup"),$("driveList"));
    library.insertBefore(details,library.querySelector("div"));
    library.insertBefore(picker,details);
    picker.onchange=()=>controls.play(rows[Number(picker.value)]);
    const labels=new Map(), enabled=()=>asset&&currentKey?.endsWith(":astra_fit");
    function category(id){
      const n=id.slice(4);
      if(/^(walk|run|jog|sprint|turn|strafe|step|slope|slide)/.test(n))return "移動 · 步態與轉向";
      if(/^(jump|roll|dodge|evade|vault|land|fall|tumbling|acrobatic|wall|kip)/.test(n))return "跳躍 · 翻滾與閃避";
      if(/^(crouch|sneak|crawl)/.test(n))return "潛行 · 蹲伏與爬行";
      if(/^(emote|dance|gesture|talk|dialogue|victory|play|look)/.test(n))return "表情 · 對話與演出";
      if(/^(coop|pet_|guild)/.test(n))return "互動 · 合作與夥伴";
      if(/^(idle|sit|lay|get_|tavern|eat|drink|camp)/.test(n))return "日常 · 待機與休息";
      if(/^(climb|ledge|rope|tightrope)/.test(n))return "探險 · 攀爬與懸掛";
      if(/^(swim|dive|fly|glide|mount|vehicle)/.test(n))return "探險 · 水陸空移動";
      if(/^(status|corrupt|death|defeated|hit|knock|stagger|getup)/.test(n))return "受擊 · 狀態與恢復";
      if(/^(carry|lift|push|pickup|putdown|reach|chest|door|search|interact|equip|torch)/.test(n))return "生活技能 · 探險";
      if(/^(cook|craft|farm|gather|dig|wood|life|homestead|fish|mine)/.test(n))return "生活技能 · 採集製造";
      if(/^(pistol|rifle|reload|bow|spell)/.test(n))return "招式 · 遠距離";
      if(/^(sword|melee|fist|ninja|shield|counter)/.test(n))return "招式 · 近距離";
      if(/^(greatsword|spear|staff)/.test(n))return "雙手武器";
      return ui.classify(id);
    }
    function group(name){
      if(!ui.groups.has(name)){
        const box=document.createElement("section"),h=document.createElement("h3"),items=document.createElement("div");
        h.textContent=name;items.className="group";items.id="clipGroup39-"+ui.groups.size;
        box.append(h,items);panel.append(box);ui.groups.set(name,{box,items});
      }
      return ui.groups.get(name);
    }
    function bind(b,id){
      b.dataset.driveId=id;
      const label=labels.get(b)||b.getAttribute("aria-label")||id;
      labels.set(b,label);
      const available=actions.has(id);
      b.setAttribute("aria-label",label+(available?"":"（無對應骨架）"));
      b.setAttribute("aria-disabled",String(!available));
      b.title=available?id+" · "+actions.get(id).length+" 個來源":"無對應骨架 · "+id;
    }
    let mounted=null, keys=[], last=null;
    function mount(){
      library.hidden=!enabled();library.style.display=enabled()?"grid":"none";
      for(const k of Object.keys(buttons))if(k.startsWith("driveIcon-"))delete buttons[k];
      keys=[];labels.clear();mounted=null;
      for(const b of $("motions").children){
        delete b.dataset.driveId;
        if(!enabled())b.removeAttribute("title");
      }
      if(!enabled())return;
      const done=new Set();
      for(const [key,id] of Object.entries(basic)){
        bind(buttons["motion-"+key],id);done.add(id);
      }
      // The fitting player owns the local sleeve test and its loading state.
      done.add("chr_sleeve_cycle");
      for(const b of panel.querySelectorAll("button")){
        const m=/^clip39-(\d+)-/.exec(b.dataset.action);
        if(!m)continue;
        const key=$("clipSelect").options[1+Number(m[1])]?.value;
        const id=asset.actualClips.get(key)?.name;
        if(!id||done.has(id)||id.startsWith("骨架 ")){b.remove();continue;}
        bind(b,id);done.add(id);
      }
      const ids=new Set([...actions.keys(),...Object.values(asset.clips).filter(Boolean).map(c=>c.name)]);
      for(const id of [...ids].sort()){
        if(done.has(id))continue;
        const cat=category(id), {items}=group(cat), key="driveIcon-"+id;
        const title=motionTranslations.get(id)||motionTranslations.get(id.slice(4));
        iconButton(items.id,key,title?title+" · "+id:id,ui.iconFor(id,cat),()=>{},false);
        const b=buttons[key];ui.decorateAction(b,id);bind(b,id);
        b.classList.add("driveExtra");
        const caption=document.createElement("span");caption.className="driveCaption";
        caption.textContent=title||id.slice(4).split("_").slice(-2).join(" ");
        b.append(caption);
      }
      for(const {box} of ui.groups.values()){
        const h=box.querySelector("h3");
        h.onclick=()=>box.classList.toggle("fold");
      }
      keys=[...root.querySelectorAll("[data-drive-id]")];
      mounted=asset;filter();sync();
      if(last!==asset){
        last=asset;
        if(!controls.active() && state.motion!=="clip:study:chr_sleeve_cycle") controls.play(chosen.get("chr_walk"));
      }
    }
    function filter(){
      const visible=new Set(controls.filtered().map(r=>r.action));
      const all=controls.filtered().length===rows.length;
      for(const b of keys){
        if(b.closest("#motions"))continue;
        b.hidden=!all&&!visible.has(b.dataset.driveId);
      }
      for(const {box,items} of ui.groups.values()){
        const count=items.querySelectorAll("button:not([hidden])").length;
        box.hidden=!count;
        box.querySelector("h3").dataset.count=String(count);
        if(!all)box.classList.remove("fold");
      }
      $("driveCount").textContent=visible.size+" 動作 · "+controls.filtered().length+" 筆";
    }
    function sync(){
      if(!enabled()||mounted!==asset)return;
      const current=views[0]?.clip?.driveAction;
      buttons["motion-rollIdle"].hidden=false;
      for(const b of keys){
        const id=b.dataset.driveId;
        if(!actions.has(id)){
          b.setAttribute("aria-disabled","true");
          b.setAttribute("aria-label",labels.get(b)+"（無對應骨架）");
        }
        const pressed=String(current===id&&state.motion!=="quad");
        if(b.getAttribute("aria-pressed")!==pressed)b.setAttribute("aria-pressed",pressed);
      }
    }
    function show(row){
      chosen.set(row.action,row);
      picker.replaceChildren(...actions.get(row.action).map(r=>{
        const o=new Option(r.group+" · "+r.path.split("/").pop(),rows.indexOf(r));o.title=r.path;return o;
      }));
      picker.value=String(rows.indexOf(row));sync();
    }
    function choose(id){
      const matches=controls.filtered().filter(r=>r.action===id);
      return matches.includes(chosen.get(id))?chosen.get(id):actions.get(id)?.find(r=>matches.includes(r))||chosen.get(id);
    }
    root.addEventListener("click",e=>{
      const b=e.target.closest("[data-drive-id]");
      if(!enabled()||!b)return;
      e.stopImmediatePropagation();tooltip.hidden=true;
      const row=choose(b.dataset.driveId);
      if(row) controls.play(row);
    },true);
    // Use the same action lookup as the single-motion buttons. Only swap
    // the four slots while the original viewer constructs its views.
    let quadOwner=null, quadClips=null;
    const build=buildViews;
    buildViews=()=>{
      if(!enabled()||state.motion!=="quad"||quadOwner!==asset||!quadClips)return build();
      const original=asset.clips;
      try{asset.clips={...original,...quadClips};return build();}
      finally{asset.clips=original;}
    };
    async function quad(){
      const owner=asset;
      const pairs=await Promise.all(four.map(async key=>{
        const row=choose(basic[key]);
        const clip=await controls.load(owner,row);
        return [key,clip];
      }));
      if(owner!==asset)return;
      quadOwner=owner;quadClips=Object.fromEntries(pairs);
      if(state.motion==="quad")buildViews();else selectMotion("quad");
      $("again").click();
    }
    root.addEventListener("click",e=>{
      if(enabled()&&e.target.closest('[data-action="motion-quad"]')){
        e.stopImmediatePropagation();tooltip.hidden=true;
        quad().catch(controls.fail);
      }
    },true);
    Object.assign(ui,{mount,sync,filter,show,choose});
    ui.renderClips();
  }

  document.addEventListener("DOMContentLoaded", async () => {
    const panel = document.createElement("section");
    panel.id = "driveLibrary";
    panel.style.cssText = "display:grid;gap:6px;grid-template-columns:minmax(0,1fr);margin:6px 0 12px";
    panel.innerHTML = `<strong>Drive 骨架動作 <small id="driveCount">讀取中</small></strong>
      <input id="driveSearch" type="search" placeholder="搜尋動作、批次或版本" aria-label="搜尋骨架">
      <select id="driveGroup" aria-label="來源批次"></select>
      <select id="driveList" aria-label="骨架動作" size="5"></select>
      <div style="display:flex;gap:4px"><button>上一個</button><button>播放</button><button>下一個</button><button aria-pressed="false">連播</button></div>
      <small role="status" style="overflow-wrap:anywhere;color:#acd5d7"></small>`;
    $("roomPanel0").prepend(panel);
    const [prev,play,next,auto] = panel.querySelectorAll("button");
    const search=$("driveSearch"), group=$("driveGroup"), list=$("driveList");
    const status=panel.querySelector("[role=status]");
    for (const el of panel.querySelectorAll("input,select")) el.style.cssText="min-width:0;width:100%;background:#192630;color:#ecf4f3;border:1px solid #465964;border-radius:5px;padding:5px";
    list.style.height="110px";
    for (const button of panel.querySelectorAll("button")) button.style.cssText="flex:1;padding:4px 1px;height:auto;min-width:0";
    const get = async url => {
      const res = await fetch(url);
      if (!res.ok) throw Error("無法讀取 "+url);
      return res;
    };
    let rows, filtered, ticket=0, active=null, pending=false, lastTime=0;
    const running = () => auto.getAttribute("aria-pressed")==="true";
    function setAuto(on) {
      auto.setAttribute("aria-pressed",String(on));
      auto.textContent=on?"停止":"連播";
    }
    function fail(error) { setAuto(false); status.textContent=error.message; console.error(error); }
    try {
      rows=(await (await get("/motions.json")).json()).clips;
      rows.forEach((row,i)=>{
        const file=row.path.split("/").pop();
        const batch=row.path.match(/batch[_ ]?(\d+)/i)?.[1];
        row.group=batch?"Batch "+batch:row.path.includes(".zip/")?"方向與壓縮包":"其他版本";
        row.label="骨架 "+(i+1)+" · "+file;
        const key=file.replace(/_(combined|skeleton|body)\./,".").split(".")[0];
        const title=motionTranslations.get(key)||motionTranslations.get(key.replace(/^chr_/,""))||"";
        row.text=[title,file.replace(/^chr_/,""),row.group,"#"+(i+1)].filter(Boolean).join(" · ");
      });
      group.add(new Option("所有來源",""));
      for (const name of [...new Set(rows.map(r=>r.group))].sort((a,b)=>a.localeCompare(b,"zh",{numeric:true}))) group.add(new Option(name,name));
    } catch(e) { fail(e); return; }
    function filter() {
      ++ticket; pending=false;
      const words=search.value.toLowerCase().trim().split(/\s+/);
      filtered=rows.filter(r=>(!group.value||r.group===group.value)&&words.every(w=>(r.path+" "+r.text).toLowerCase().includes(w)));
      list.replaceChildren(...filtered.map((r,i)=>{
        const option=new Option(r.text,i); option.title=r.path; return option;
      }));
      list.selectedIndex=filtered.length?Math.max(0,filtered.indexOf(active?.row)):-1;
      $("driveCount").textContent=filtered.length+" / "+rows.length;
      for (const b of [prev,play,next,auto]) b.disabled=!filtered.length;
      setAuto(false);
      window.driveUI?.filter?.();
    }
    search.oninput=group.onchange=filter;
    filter();
    list.selectedIndex=Math.max(0,rows.findIndex(r=>r.path.endsWith("/chr_walk_fwd_combined.glb")));
    async function load(owner,row){
      const buf=await (await get("/tracks/"+row.key+".bin")).arrayBuffer();
      const clip=retarget(owner.model,row,buf);
      clip.driveAction=row.action;
      fallRecoveryClips.add(clip.name);
      return clip;
    }
    async function start(row=filtered[list.selectedIndex]) {
      if (!row) return;
      const seq=++ticket, owner=asset, before=state.motion;
      pending=true;
      try {
        if (!owner || !currentKey?.endsWith(":astra_fit")) throw Error("請先選取試裝角色");
        status.textContent="載入中 · "+row.path;
        const clip=await load(owner,row);
        if (seq!==ticket || owner!==asset || before!==state.motion) return;
        window.driveUI?.show?.(row);
        const id="drive:"+row.label;
        if (active && active.owner===owner && active.id===id && state.motion===id) {
          $("again").click();
          lastTime=0;
          status.textContent=(clip.fixedPose?"定姿 · ":"")+row.path+" · "+clip.duration.toFixed(2)+" 秒";
          return;
        }
        if (active) active.owner.actualClips.delete(active.id);
        owner.actualClips.set(id,clip);
        active={row,owner,id};
        selectMotion(id);window.driveUI?.sync?.();
        $("again").click();
        lastTime=0;
        status.textContent=(clip.fixedPose?"定姿 · ":"")+row.path+" · "+clip.duration.toFixed(2)+" 秒";
      } catch(e) { if (seq===ticket) fail(e); }
      finally { if (seq===ticket) pending=false; }
    }
    function step(by) {
      if (!filtered.length) return;
      list.selectedIndex=(list.selectedIndex+by+filtered.length)%filtered.length;
      start();
    }
    list.onchange=play.onclick=()=>start();
    list.onkeydown=e=>{if(e.key==="Enter") start();};
    prev.onclick=()=>step(-1);
    next.onclick=()=>step(1);
    auto.onclick=()=>{setAuto(!running());if(running()) start();};
    if(window.driveUI) installIcons(window.driveUI,rows,{
      active:()=>active, filtered:()=>filtered, load, fail,
      play(row){
        if(!filtered.includes(row)){
          search.value=group.value="";
          filter();
        }
        list.selectedIndex=filtered.indexOf(row);
        setAuto(false);start(row);
      }
    });
    setInterval(()=>{
      if (pending || !active || !asset || !views.length) return;
      if (active.owner!==asset) {
        if (currentKey?.endsWith(":astra_fit")) start(active.row);
        else {active=null;setAuto(false);}
      } else if (state.motion!==active.id) {
        active.owner.actualClips.delete(active.id);
        active=null;setAuto(false);status.textContent="";
      } else if (running()) {
        const view=views[0], time=view.mixer.existingAction(view.clip)?.time;
                const ended = $("loop").getAttribute("aria-pressed")==="false" && $("seekTime").value==="1000";
        if (ended || (!window.freeze && (time<lastTime || time>=view.clip.duration))) step(1);
        lastTime=time;
      }
    },60);
  });
})();
