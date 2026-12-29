"use strict";
const $ = id => document.getElementById(id);
const icons = {
  front:'M12 3a2 2 0 1 0 0 4a2 2 0 1 0 0-4 M5 10h14 M12 8v7 M12 15l-4 6 M12 15l4 6',
  turnaround:'M3 5h18v14H3z M9 5v14 M15 5v14 M6 9v6 M12 9v6 M18 9v6',
  head:'M6 10a6 6 0 0 1 12 0v4l-3 4H9l-3-4z M9 12h1 M14 12h1 M11 15h2',
  hands:'M7 14V8a1 1 0 0 1 2 0v3V5a1 1 0 0 1 2 0v6V4a1 1 0 0 1 2 0v7V6a1 1 0 0 1 2 0v7l2-2a2 2 0 0 1 3 2l-3 5-2 3H9l-5-6a1.5 1.5 0 0 1 3-1Z',
  feet:'M9 3h7l-1 9 3 4h3v4H4v-4l4-4z',
  chest:'M4 9l5-4 3 3 3-3 5 4-2 4-2-1v8H8v-8l-2 1z M8 10l4 3 4-3',
  waist:'M7 4h10l2 8 1 8h-6l-2-5-2 5H4l1-8z M5 11h14',
  dressed:'M3 8l5-4 4 2 4-2 5 4-3 5-2-1v8H8v-8l-2 1z',
  body:'M12 3a2 2 0 1 0 0 4a2 2 0 1 0 0-4 M5 14l3-5h8l3 5 M9 10v5l-2 6 M15 10v5l2 6 M9 15h6',
  clothes:'M5 13l7-7 7 7 M12 6V4a2 2 0 1 1 2 2 M5 13h14l2 4H3z',
  hair:'M4 15V9a8 8 0 0 1 16 0v8l-4-1V9l-4-2-3 5-2-1v6z',
  belt:'M3 9h18v6H3z M9 8h6v8H9z M12 11v2',
  skirt:'M8 5h8l5 14H3z M8 8h8 M8 17l2-6 M16 17l-2-6',
  scarf:'M5 5h14v5H5z M14 10v10l-3-2-3 2V10',
  jewellery:'M12 3l7 8-7 10-7-10z M5 11h14 M8 7l4 14 4-14',
  crown:'M4 7l4 4 4-6 4 6 4-4-2 11H6z',
  walk:'M14 2a2 2 0 1 0 .01 4A2 2 0 0 0 14 2 M6 13V9l6-2 3 5 4 1 M12 7l-2 8-4 6 M10 14l5 3 1 5',
  run:'M15 4a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M6 11l4-4 5 1 2 5h4 M13 8l-4 6 6 2-1 5 M9 14l-3 5H3',
  roll:'M4 13a8 8 0 1 1 4 6 M3 8l1 5 5-2 M10 14l3-5 3 5z',
  jump:'M12 3v6 M9 6l3-3 3 3 M5 14l5-2 3 2 4-2 M10 12l1 6-5 2 M11 18l5 2 3-2',
  squat:'M12 5a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M13 9l-4 5 6 2-3 5H8 M11 11l6 1 3-2',
  idle:'M10 6a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M12 9v7 M8 14l2-4h4l2 4 M12 16l-3 5 M12 16l3 5',
  quad:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  orbit:'M4 9a8 8 0 0 1 13-4l2 3 M19 3v5h-5 M20 15a8 8 0 0 1-13 4l-2-3 M5 21v-5h5 M12 9v6 M9 12h6',
  reset:'M4 12a8 8 0 1 1 3 6 M4 6v6h6',
  left:'M16 5l-7 7 7 7 M4 5v14', right:'M8 5l7 7-7 7 M20 5v14',
  split:'M3 5h18v14H3z M12 5v14',
  folder:'M3 7h7l2 2h9l-2 10H3z M3 7V5h7l2 2h7v2',
  drive:'M6 18h12a4 4 0 0 0 1-8 6 6 0 0 0-11-2 5 5 0 0 0-2 10z',

};
const buttons = {};
const tooltip = $("tooltip");
function iconButton(container, id, label, icon, click, pressed) {
  const button = document.createElement("button");
  button.type = "button";
  button.dataset.action = id;
  button.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="' + icons[icon] + '"/></svg>';
  button.addEventListener("click", () => { if (button.getAttribute("aria-disabled") !== "true") click(); });
  const tip = () => {
    tooltip.textContent = button.getAttribute("aria-label");
    tooltip.hidden = false;
    const rect = button.getBoundingClientRect();
    tooltip.style.left = Math.max(4, Math.min(rect.left, innerWidth - tooltip.offsetWidth - 4)) + "px";
    tooltip.style.top = (rect.bottom + tooltip.offsetHeight + 8 < innerHeight ? rect.bottom + 5 : rect.top - tooltip.offsetHeight - 5) + "px";
  };
  button.addEventListener("pointerenter", tip);
  button.addEventListener("pointerleave", () => { tooltip.hidden = true; });
  button.addEventListener("focus", tip);
  button.addEventListener("blur", () => { tooltip.hidden = true; });
  button.addEventListener("click", () => { tooltip.hidden = true; });
  $(container).append(button);
  buttons[id] = button;
  setButton(id, label, pressed);
}
function setButton(id, label, pressed, unavailable) {
  const button = buttons[id];
  button.setAttribute("aria-label", unavailable ? label + "（" + unavailable + "）" : label);
  if (pressed !== undefined) button.setAttribute("aria-pressed", String(pressed));
  if (unavailable) button.setAttribute("aria-disabled", "true");
  else button.removeAttribute("aria-disabled");
}

const characterId = /^chr_[a-z0-9]+(?:_[a-z0-9]+)*$/;
const creatureId = /^(?:cr|ch)[_-][a-z0-9]+(?:[_-][a-z0-9]+)*$/;
const versionId = /^[a-z0-9][a-z0-9_-]*$/;
const lodName = /(?:^|[_-])(?:game_lod|lod\d*)(?:[_-]|$)/i;
const isCharacter = id => typeof id === "string" && characterId.test(id) && !lodName.test(id) && !id.endsWith("_03b_blender");
const characterLabel = id => id === "chr_warden_temple_light" ? "阿爾俊 · " + id : id;
const mountedFile = path => "/__local_drive__/read?path=" + encodeURIComponent(path);
const referenceViews = {
  front:["正面圖","front"],
  oblique:["斜側面","front"],
  side:["側面","front"],
  back:["背面","front"],
  turnaround:["多視圖","turnaround"],
};
const parts = {
  full:["全身","front",[],1.00],
  head:["頭","head",["Head","Neck"],.28],
  hands:["手","hands",["LeftHand","RightHand"],.34],
  feet:["腳","feet",["LeftFoot","RightFoot","LeftToes","RightToes"],.28],
  chest:["胸肩","chest",["UpperChest","LeftShoulder","RightShoulder"],.39],
  waist:["腰臀","waist",["Hips","Spine"],.4],
};
const layers = {
  dressed:["著裝","dressed"], body:["空身","body"], clothes:["純服裝","clothes"], hair:["純頭髮","hair"],
};
const garments = {
  crown:["頭冠與耳飾","crown",/^(?:Woven diadem|Diadem |Hoop earring|Temple pendant bead|Embossed leaf vein|Pierced lotus rib|Sacred bodhi leaf|Seal centre)/i],
  tunic:["立領上衣","dressed",/^(?:Ivory sleeveless|Bound sleeveless)/i],
  stole:["肩巾","scarf",/^Single shoulder stole/i],
  arms:["臂飾","jewellery",/^Ritual arm jewellery/i],
  girdle:["腰帶與垂帶","belt",/^(?:(?:(?:Golden|Multilayer ceremonial|Jade) belt)|Asymmetric green girdle|Gold bound tassel|Lotus front tabard|Lower jade bead|Hanging silk thread)/i],
  skirt:["外裙","skirt",/^Embroidered flared /i],
  trousers:["長褲","waist",/^(?:Gathered ivory trouser|Brocaded ankle gathering)/i],
  sandals:["涼鞋與護脛","feet",/^(?:Layered sandal sole|Leather instep strap|Sandal gold binding|Shin guard)/i],
  censer:["香爐吊飾","jewellery",/^(?:Censer|Suspension jade)/i],
};
function selectMotion(id) {
  if (asset?.cycles && state.motion === id) return;
  // Keep the pose actually on screen, including an interrupted transition.
  const from = views.find(view => view.id === id && view.drawn) || views.find(view => view.drawn);
  const previous = from && asset?.cycles ? snapshotPose(from, true) : views[0]?.transition;
  state.motion = id;
  orbitStarted = previous ? orbitStarted - clock : 0;
  buildViews();
  for (const view of views) {
    if (!previous || !view.clip) continue;
    view.transition = previous;
    // Give a new roll or jump time to take the outgoing pose before lift-off.
    view.leadIn = asset.cycles.has(view.clip.name) ? 0 : switchSeconds / 2;
  }
  rememberView();
}

const motions = {
  walk:["走路","walk",["chr_walk","walk","walking"]],
  run:["跑步","run",["chr_run","run","running"]],
  roll:["翻滾（鏡頭跟隨）","roll",["chr_roll_dodge","roll_dodge","roll","dodge_roll"]],
  rollIdle:["翻滾接待機","roll",["roll_to_standing_idle"]],
  jump:["跳躍","jump",["chr_jump","jump","jumping"]],
  squat:["蹲下起立","squat",["squat_to_stand","squat_stand","crouch_to_stand","crouch_stand","chr_sneak_idle_to_idle","chr_getup"]],
  idle:["待機","idle",["chr_idle","idle","standing_watch"]],
};
const motionTranslations = new Map();
for (const [label,,aliases] of Object.values(motions)) {
  for (const alias of aliases) motionTranslations.set(alias,label);
}
for (const [category,actions] of Object.entries(window.COSMI_CATALOG?.ACTIONS || {})) {
  const prefixes = category === "character" ? ["","chr_"] : ["","cr_","ch_"];
  for (const {id,zh} of actions) {
    for (const prefix of prefixes) motionTranslations.set(prefix + id,zh);
  }
}
// These actions occur in the accepted GLB and are newer than or outside the catalog.
const additionalMotionTranslations = {
  idle_art:"展示定格",
  roll_to_standing_idle:"翻滾接待機",
  run_to_jump:"跑步接跳躍",
  run_to_standing_idle:"跑步接待機",
  squat_to_stand:"蹲下起立",
  chr_jump_forward:"向前跳躍",
  chr_jump_backward:"向後跳躍",
  chr_jump_left:"向左跳躍",
  chr_jump_right:"向右跳躍",
  chr_roll_dodge_backward:"向後翻滾閃避",
  chr_roll_dodge_left:"向左翻滾閃避",
  chr_roll_dodge_right:"向右翻滾閃避",
};
for (const [id,label] of Object.entries(additionalMotionTranslations)) motionTranslations.set(id,label);

function motionDisplayName(clip) {
  const name = clip.name;
  const key = name.toLowerCase().replace(/[\s.-]+/g,"_");
  const zh = motionTranslations.get(key) ?? motionTranslations.get(key.replace(/^(?:chr|cr|ch)_/,""));
  return zh ? zh + " · " + name : /\p{Script=Han}/u.test(name) ? name : name + " · 中文名稱未登錄";
}

const four = ["run","roll","jump","squat"];
const defaults = {part:"full",layer:"dressed",motion:"quad",orbit:false,view:"front"};
const state = {...defaults};
const storageKey = "cosmimera.character-viewer.v1";
const number = (value, fallback) => Number.isFinite(value) ? value : fallback;
function storageWarning() {
  $("storageNote").hidden = false;
  $("storageNote").textContent = "瀏覽器儲存空間無法使用，部分操作可能無法保留。";
}
function readPreferences() {
  try {
    const saved = JSON.parse(localStorage.getItem(storageKey));
    if (saved && typeof saved === "object" && !Array.isArray(saved)) return saved;
  } catch { storageWarning(); }
  return {};
}
const preferences = readPreferences();
for (const field of ["versions","selection"]) {
  const value = preferences[field];
  if (!value || typeof value !== "object" || Array.isArray(value)) preferences[field] = {};
}
let saveTimer;
function savePreferences() {
  clearTimeout(saveTimer);
  try { localStorage.setItem(storageKey, JSON.stringify(preferences)); }
  catch { storageWarning(); }
}
function scheduleSave() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(savePreferences, 180);
}
window.addEventListener("pagehide", savePreferences);

let filesDatabase;
function getFilesDatabase() {
  filesDatabase ||= new Promise((resolve, reject) => {
    const request = indexedDB.open("cosmimera-character-viewer", 1);
    request.onupgradeneeded = () => request.result.createObjectStore("files");
    request.onsuccess = () => resolve(request.result);
    request.onerror = request.onblocked = () => reject(Error("無法開啟本機檔案記憶"));
  });
  return filesDatabase;
}
async function storedFiles(key, value) {
  try {
    const db = await getFilesDatabase();
    return await new Promise((resolve, reject) => {
      const tx = db.transaction("files", value === undefined ? "readonly" : "readwrite");
      const store = tx.objectStore("files");
      const request = key instanceof IDBKeyRange ? store.getAll(key)
      : value === undefined ? store.get(key) : store.put(value,key);
      tx.oncomplete = () => resolve(request.result);
      tx.onabort = tx.onerror = () => reject(tx.error);
    });
  } catch { storageWarning(); }
}
const localReview = ["localhost","127.0.0.1","[::1]"].includes(location.hostname);
let refs = {};
let imageZoom = 1, imageX = 0, imageY = 0, imageDrag;
const picture = $("picture"), imageFrame = $("imageFrame"), image = picture.querySelector("img");
const clamp = (value,min,max) => Math.min(max,Math.max(min,value));
function imagePosition() {
  const saved = preferences.versions[currentKey]?.images?.[state.view];
  imageZoom = clamp(number(saved?.zoom,1),1,8);
  imageX = number(saved?.x,0);
  imageY = number(saved?.y,0);
  paintImage();
}
function saveImagePosition() {
  if (!currentKey) return;
  const record = preferences.versions[currentKey] ||= {};
  record.images ||= {};
  record.images[state.view] = {zoom:imageZoom,x:imageX,y:imageY};
  scheduleSave();
}
function resetImage() { imageZoom = 1; imageX = imageY = 0; paintImage(); saveImagePosition(); }
function paintImage() { imageFrame.style.transform = "translate(" + imageX + "px," + imageY + "px) scale(" + imageZoom + ")"; }
function showImage() {
  for (const [id,[label]] of Object.entries(referenceViews)) {
    const key = "view-"+id;
    const legacy = refs[id]?.includes("_legacy.");
    buttons[key].hidden = !refs[id];
    buttons[key].textContent = label + (legacy ? "（舊版）" : "");
    setButton(key,buttons[key].textContent,state.view === id,refs[id] ? "" : "未提供圖片");
  }
  imagePosition();
  const label = referenceViews[state.view][0];
  image.hidden = imageFrame.hidden = true;
  $("imageMessage").hidden = false;
  $("imageMessage").textContent = refs[state.view] ? "載入" + label + "…" : "請匯入 2D 參考圖";
  if (!refs[state.view]) { image.removeAttribute("src"); return; }
  image.alt = characterLabel(selectedSubject) + " · " + label;
  image.src = refs[state.view];
  if (image.complete && image.naturalWidth) imageLoaded();
}
function fitImage() {
  if (image.hidden || !image.naturalWidth) return;
  const width = image.naturalWidth, height = image.naturalHeight;
  const scale = Math.min(picture.clientWidth / width,picture.clientHeight / height);
  imageFrame.style.width = image.style.width = width * scale + "px";
  imageFrame.style.height = image.style.height = height * scale + "px";
}
function imageLoaded() {
  image.hidden = imageFrame.hidden = false;
  $("imageMessage").hidden = true;
  fitImage();
}
new ResizeObserver(fitImage).observe(picture);
image.addEventListener("load", imageLoaded);
image.addEventListener("error", () => { image.hidden = imageFrame.hidden = true; $("imageMessage").textContent = "找不到 2D 圖片，可用右上角圖示選取本機檔案。"; });
$("picture").addEventListener("wheel", event => {
  if (image.hidden) return;
  event.preventDefault();
  imageZoom = clamp(imageZoom * Math.exp(-event.deltaY * .002),1,8);
  if (imageZoom === 1) imageX = imageY = 0;
  paintImage();
  saveImagePosition();
}, {passive:false});
function pointerDrag(area, start, move, stop = () => {}) {
  let pointer = null;
  area.addEventListener("pointerdown", event => {
    if (event.button !== 0 || pointer !== null || !start(event)) return;
    pointer = event.pointerId;
    area.setPointerCapture(pointer);
  });
  window.addEventListener("pointermove", event => {
    if (pointer === event.pointerId) move(event);
  });
  const end = event => {
    if (pointer === null || (event.type !== "blur" && pointer !== event.pointerId)) return;
    pointer = null;
    stop();
  };
  window.addEventListener("pointerup",end);
  window.addEventListener("pointercancel",end);
  window.addEventListener("blur",end);
}
pointerDrag(picture, event => {
  if (imageZoom === 1) return false;
  imageDrag = [event.clientX-imageX,event.clientY-imageY];
  return true;
}, event => {
  imageX = event.clientX-imageDrag[0]; imageY = event.clientY-imageDrag[1]; paintImage(); saveImagePosition();
});
$("picture").addEventListener("dblclick", resetImage);

let split = clamp(number(preferences.split,34),15,85);
let focus = ["reference","model"].includes(preferences.focus) ? preferences.focus : "";
const comparison = $("comparison"), handle = $("handle");
function updateSplit() {
  Object.assign(preferences,{split,focus});
  scheduleSave();
  comparison.style.setProperty("--split",split + "%");
  if (focus) comparison.dataset.focus = focus;
  else delete comparison.dataset.focus;
  for (const side of ["reference","model"]) {
    const label = side === "reference" ? "2D" : "3D";
    $(side).inert = Boolean(focus && focus !== side);
    setButton("split-"+side,focus === side ? "還原雙欄" : "展開 " + label + "、收合另一側",focus === side);
  }
  const visibleWidth = focus === "reference" ? 100 : focus === "model" ? 0 : split;
  handle.setAttribute("aria-valuenow",String(Math.round(visibleWidth)));
  handle.setAttribute("aria-valuetext","2D " + Math.round(visibleWidth) + "%");
}
function setSplit(value) { focus = ""; split = clamp(value,15,85); updateSplit(); }
pointerDrag(handle, () => {
  comparison.classList.add("dragging");
  return true;
}, event => {
  const rect = comparison.getBoundingClientRect();
  setSplit((event.clientX-rect.left-6) / Math.max(1,rect.width-12) * 100);
}, () => comparison.classList.remove("dragging"));
handle.addEventListener("dblclick", () => setSplit(34));
handle.addEventListener("keydown", event => {
  if (event.key === "ArrowLeft" || event.key === "ArrowRight") setSplit(split + (event.key === "ArrowRight" ? 3 : -3));
  else if (event.key === "Home" || event.key === "End") { focus = event.key === "Home" ? "model" : "reference"; updateSplit(); }
  else if (event.key === "Escape" || event.key === "Enter") { focus = ""; updateSplit(); }
  else return;
  event.preventDefault();
});

let renderer, views = [], asset, loadRevision = 0, frame = 0, clock = 0, previousFrame = 0;
let alignedCamera = false;
let advancePlayback = seconds => seconds, updatePlayback;
let yaw = 0, pitch = 0, zoom = 1, orbitStarted = 0, modelDrag;
const stage = $("stage"), tiles = $("tiles");
const materialTextures = new Set(["map","normalMap","roughnessMap","metalnessMap","emissiveMap","aoMap","alphaMap"]);

function createRenderer() {
  const result = new THREE.WebGLRenderer({antialias:true, alpha:true});
  result.setPixelRatio(Math.min(devicePixelRatio,1.75));
  result.outputEncoding = THREE.sRGBEncoding;
  result.setClearColor(0,0);
  stage.prepend(result.domElement);
  result.domElement.setAttribute("aria-hidden","true");
  return result;
}

function classify(mesh, arjun) {
  const {reviewLayer, reviewGarment} = mesh.userData;
  if (reviewLayer === "body" || reviewLayer === "hair") return [reviewLayer,""];
  if (reviewLayer === "clothes") return ["clothes",Object.hasOwn(garments,reviewGarment) ? reviewGarment : "other"];
  if (!arjun) return ["unspecified",""];
  if (/^(?:Bare (?:foot|leg)|Body\b|Ear(?:\.|$)|Finger |Face\b|Head\b|Neck(?:\.|$)|Palm\.|Toe )/i.test(mesh.name)) return ["body",""];
  if (/^(?:Crown swept lock|Hair\b|Swept curl|Temple flick)/i.test(mesh.name)) return ["hair",""];
  const garment = Object.keys(garments).find(id => garments[id][2].test(mesh.name));
  return garment ? ["clothes",garment] : ["unspecified",""];
}

const fittingParts = {
  inner:["內層","dressed"],middle:["中層","dressed"],outer:["外層","clothes"],
  bottoms:["下身","waist"],hat:["帽子","crown"],footwear:["鞋襪","feet"],
  hands:["手套與腕飾","hands"],studio_frames:["眼鏡","head"],ear:["耳環","jewellery"],pack:["背包","belt"],
};
async function inspectAsset(gltf) {
  const model = gltf.scene;
  model.updateMatrixWorld(true);
  const bounds = new THREE.Box3().setFromObject(model);
  if (bounds.isEmpty()) throw new Error("GLB 沒有可顯示的網格");

  const meshes = [];
  const bones = new Set();
  model.traverse(node => {
    if (node.isBone) bones.add(node.name);
    if (node.isMesh) meshes.push(node);
  });
  // A glTF node with several primitives becomes a Group in the vendored loader.
  const definitions = meshes.map(mesh => {
    const reference = gltf.parser.associations.get(mesh) || gltf.parser.associations.get(mesh.parent);
    const node = gltf.parser.json.nodes[reference?.type === "nodes" ? reference.index : reference?.nodes];
    return {mesh, name:node?.name || mesh.name, skin:node?.skin, userData:{...mesh.userData,...node?.extras}};
  });
  const namedArjun = definitions.some(({name}) => /^Ivory sleeveless standing-collar tunic/i.test(name))
    && definitions.some(({name}) => /^Layered sandal sole/i.test(name));
  const variants = new Map();
  const meshInfo = await Promise.all(definitions.map(async definition => {
    const [layer,category] = classify(definition,namedArjun);
    const garment = model.userData.rainProfile && definition.userData.wardrobeSlot || category;
    const mesh = definition.mesh;
    const {coveredBySlot,uncoveredMesh} = definition.userData;
    if (coveredBySlot && Number.isInteger(uncoveredMesh)) {
      if (!variants.has(uncoveredMesh)) variants.set(uncoveredMesh,gltf.parser.getDependency("mesh",uncoveredMesh));
      const body = await variants.get(uncoveredMesh);
      const part = body.isMesh ? body : body.children[mesh.parent.children.indexOf(mesh)];
      if (!part?.isMesh) throw new Error("遮體缺少對應的完整皮膚網格");
      return {mesh,skin:definition.skin,layer,garment,coveredBySlot,baseGeometry:mesh.geometry,uncoveredGeometry:part.geometry};
    }
    const slot = definition.userData.wardrobeSlot;
    const pair = definition.userData.wardrobeMeshes;
    if (!slot || !Array.isArray(pair)) return {mesh,skin:definition.skin,layer,garment};
    const entry = {mesh,skin:definition.skin,layer,garment,slot,ownerSlot:definition.userData.wardrobeOwnerSlot,
      slotLabel:definition.userData.wardrobeLabel,baseGeometry:mesh.geometry,baseMaterial:mesh.material};
    const alternateId = pair[1];
    if (!variants.has(alternateId)) variants.set(alternateId,gltf.parser.getDependency("mesh",alternateId));
    const alternate = await variants.get(alternateId);
    const count = gltf.parser.json.meshes[pair[0]].primitives.length;
    const index = count === 1 ? 0 : mesh.parent.children.indexOf(mesh);
    const parts = alternate.isMesh ? [alternate] : alternate.children;
    if (index >= parts.length && index < count) {
      return entry;
    }
    const part = parts[index];
    if (!part?.isMesh) throw new Error("替代衣件缺少對應裁片 " + slot);
    const material = part.material.clone();
    for (const flag of ["skinning","morphTargets","morphNormals"]) material[flag] = mesh.material[flag];
    return {...entry,alternateGeometry:part.geometry,alternateMaterial:material};
  }));
  const names = new Map(gltf.animations.map(clip => [clip.name.toLowerCase().replace(/[\s.-]+/g,"_"),clip]));
  const clips = Object.fromEntries(Object.entries(motions).map(([id,[,,aliases]]) => [id,aliases.map(name => names.get(name)).find(Boolean)]));
  return {
    model, meshInfo, bones, clips,
    actualClips:new Map(gltf.animations.map((clip,index) => ["clip:" + index + ":" + clip.name,clip])),
    outfit:new Map(definitions.filter(d => d.userData.wardrobeDefault === "off")
      .map(d => [d.userData.wardrobeSlot, "off"])), hasWardrobe:variants.size > 0, variantSources:await Promise.all(variants.values()),
    center:bounds.getCenter(new THREE.Vector3()), height:bounds.getSize(new THREE.Vector3()).y || 1,
    layers:new Set(meshInfo.map(info => info.layer)),
    garments:new Set(meshInfo.map(info => info.garment).filter(Boolean)),
  };
}

function disposeWardrobeAsset(item) {
  $("wardrobeTools").hidden = $("clipTools").hidden = true;
  if (!item) return;
  disposeModel(item.model);
  item.variantSources.forEach(disposeModel);
  item.meshInfo.forEach(entry => entry.alternateMaterial?.dispose());
}

function disposeModel(model) {
  const geometries = new Set(), materials = new Set(), textures = new Set();
  model.traverse(node => {
    if (!node.isMesh) return;
    geometries.add(node.geometry);
    for (const material of [].concat(node.material)) {
      materials.add(material);
      for (const property of materialTextures) if (material[property]) textures.add(material[property]);
    }
  });
  geometries.forEach(geometry => geometry.dispose());
  materials.forEach(material => material.dispose());
  textures.forEach(texture => { texture.dispose(); texture.image?.close?.(); });
}

function cloneRig(model, meshInfo) {
  const clone = model.clone(true);
  const nodes = new Map(), pairs = [];
  model.traverse(node => pairs.push(node));
  clone.traverse(node => nodes.set(pairs[nodes.size],node));
  const skeletons = new Map();
  for (const {mesh:original,skin} of meshInfo) {
    if (!original.isSkinnedMesh) continue;
    const key = skin ?? original.skeleton;
    if (!skeletons.has(key)) {
      skeletons.set(key,new THREE.Skeleton(original.skeleton.bones.map(bone => nodes.get(bone)),original.skeleton.boneInverses));
    }
    const node = nodes.get(original);
    node.bind(skeletons.get(key),original.bindMatrix);
    // The r128 frustum bounds describe the bind pose. Root-motion clips can leave them.
    node.frustumCulled = false;
  }
  return {clone,nodes,skeletons};
}

function poseSamples(geometry) {
  const positions = geometry.attributes.position;
  const extremes = [[Infinity,0],[-Infinity,0],[Infinity,0],[-Infinity,0],[Infinity,0],[-Infinity,0]];
  for (let index = 0; index < positions.count; index++) {
    const values = [positions.getX(index),positions.getY(index),positions.getZ(index)];
    for (let axis = 0; axis < 3; axis++) {
      const offset = axis * 2;
      if (values[axis] < extremes[offset][0]) extremes[offset] = [values[axis],index];
      if (values[axis] > extremes[offset+1][0]) extremes[offset+1] = [values[axis],index];
    }
  }
  return [...new Set(extremes.map(([,index]) => index))];
}
function createView(id, clip) {
  const scene = new THREE.Scene();
  const {clone,nodes,skeletons} = cloneRig(asset.model,asset.meshInfo);
  scene.add(clone);
  scene.add(new THREE.HemisphereLight(0xfff1e3,0x98b0c6,1.0));
  for (const [xyz,power] of [[[-6,7,5],1.0], [[-4,3,-5],.65]]) {
    const light = new THREE.DirectionalLight(0xfff5e8,power);
    light.position.set(...xyz);
    scene.add(light);
  }
  const meshes = asset.meshInfo.map(info => ({...info,mesh:nodes.get(info.mesh)}));
  const bones = new Map();
  clone.traverse(node => { if (node.isBone) bones.set(node.name,node); });
  const root = bones.get("Root") || bones.get("Hips");
  clone.updateMatrixWorld(true);
  const restRoot = root?.getWorldPosition(new THREE.Vector3());
  const camera = new THREE.PerspectiveCamera(34,1,asset.height / 200,asset.height * 100);
  const mixer = new THREE.AnimationMixer(clone);
  if (clip) {
    const action = mixer.clipAction(clip).setLoop(THREE.LoopOnce,1);
    action.clampWhenFinished = true;
    action.play();
  }
  return {id, clip, scene, clone, camera, mixer, meshes, bones, root, restRoot, restRootLocal:root?.position.clone(), skeletons};
}

// A viseme and an expression can drive the same jaw displacement.
// Use the face's budget for all primitives, including eyes with fewer targets.
const mouthTargets = new Set([
  "Viseme_A", "Viseme_I", "Viseme_U", "Viseme_E", "Viseme_O", "Viseme_MBP",
  "Smile", "Surprise", "Angry", "Sad", "JawOpen"
]);
function prepareMouthDraw(view) {
  const parts = view.mouthParts ||= view.meshes.flatMap(({mesh}) => {
    if (!mesh.morphTargetInfluences) return [];
    const indices = Object.entries(mesh.morphTargetDictionary || {})
      .filter(([name]) => mouthTargets.has(name)).map(([,i]) => i);
    return indices.length ? [{mesh, indices}] : [];
  });
  let total = 1;
  for (const {mesh, indices} of parts) {
    if (indices.length !== mouthTargets.size) continue;
    let sum = 0;
    for (const i of indices) sum += Math.max(0, mesh.morphTargetInfluences[i]);
    total = Math.max(total, sum);
  }
  if (total === 1) return;
  const saved = [];
  for (const {mesh, indices} of parts) {
    const weights = mesh.morphTargetInfluences;
    saved.push([mesh,weights]);
    const next = weights.slice();
    for (const i of indices) if (next[i] > 0) next[i] /= total;
    mesh.morphTargetInfluences = next;
  }
  return () => {
    for (const [mesh, weights] of saved) mesh.morphTargetInfluences = weights;
  };
}

// r128 has four shader slots when morph normals are enabled, or eight for positions alone.
function prepareMorphDraw(entry) {
  const mesh = entry.mesh;
  const weights = mesh.morphTargetInfluences;
  const geometry = mesh.geometry;
  const limit = mesh.material.morphNormals ? 4 : 8;
  if (!mesh.visible || !weights || weights.length <= limit || !geometry.morphTargetsRelative) return;
  const active = [];
  for (let i = 0; i < weights.length; i++) if (weights[i]) active.push(i);
  if (active.length <= limit) return;

  entry.morphDraws ||= new Map();
  let draw = entry.morphDraws.get(geometry);
  if (!draw) {
    draw = new THREE.BufferGeometry();
    draw.setIndex(geometry.index);
    for (const [name, attribute] of Object.entries(geometry.attributes)) {
      if (!/^morph(Target|Normal)\d+$/.test(name)) draw.setAttribute(name, attribute);
    }
    draw.groups = geometry.groups;
    draw.drawRange = geometry.drawRange;
    draw.boundingSphere = geometry.boundingSphere;
    draw.morphTargetsRelative = true;
    for (const name of ["position","normal"]) {
      if (!geometry.morphAttributes[name]) continue;
      const attribute = new THREE.Float32BufferAttribute(new Float32Array(geometry.attributes.position.count * 3), 3);
      draw.morphAttributes[name] = [attribute.setUsage(THREE.DynamicDrawUsage)];
    }
    entry.morphDraws.set(geometry,draw);
  }
  for (const [name,[combined]] of Object.entries(draw.morphAttributes)) {
    combined.array.fill(0);
    for (const i of active) {
      const source = geometry.morphAttributes[name][i];
      const weight = weights[i];
      for (let j = 0, offset = 0; j < source.count; j++) {
        combined.array[offset++] += weight * source.getX(j);
        combined.array[offset++] += weight * source.getY(j);
        combined.array[offset++] += weight * source.getZ(j);
      }
    }
    combined.needsUpdate = true;
  }
  mesh.geometry = draw;
  mesh.morphTargetInfluences = [1];
  return () => {
    mesh.geometry = geometry;
    mesh.morphTargetInfluences = weights;
  };
}

// Blender surface samples are local, version-bound supplements to standard glTF animation.
// Each frame stores a float32 center and signed 0.1 mm offsets in Blender XYZ.
function surfaceSource(gltf, source) {
  const meta = gltf.parser.json.asset.extras?.reviewSurface;
  if (!meta || typeof source !== "string") return null;
  const url = new URL(source,location.href);
  const mounted = url.pathname === "/__local_drive__/read";
  const modelPath = mounted ? url.searchParams.get("path") : url.pathname;
  if (url.origin !== location.origin || !modelPath?.endsWith(".glb")) return null;
  const {points,frames,rate,sha256} = meta;
  if (!Number.isSafeInteger(points) || points <= 0 || points > 2000000 || rate !== 30 ||
      !Array.isArray(frames) || frames.length !== gltf.animations.length ||
      !Array.isArray(sha256) || sha256.length !== frames.length ||
      sha256.some(hash => !/^[a-f0-9]{64}$/.test(hash)) ||
      frames.some((n,i) => !Number.isInteger(n) || n < 1 || n !== 1 + Math.round(gltf.animations[i].duration * rate))) {
    throw Error("模型動作與逐幀網格的時間不符");
  }
  // Sorted, disjoint ranges are expressed in vertices, relative to each frame.
  const ranges = meta.overrideRanges ?? [];
  if (!Array.isArray(ranges)) throw Error("逐幀網格範圍無效");
  let end = 0, replaced = 0;
  for (const pair of ranges) {
    if (!Array.isArray(pair) || pair.length !== 2 || !pair.every(Number.isSafeInteger) ||
        pair[0] < end || pair[1] <= 0 || pair[0] + pair[1] > points) {
      throw Error("逐幀網格範圍無效");
    }
    end = pair[0] + pair[1];
    replaced += pair[1];
  }
  // Appended ranges can share the earlier compressed frame stream.
  const basePoints = meta.basePoints ?? points;
  if (!Number.isSafeInteger(basePoints) || basePoints < 1 || basePoints > points)
    throw Error("逐幀網格基底無效");
  let covered = basePoints;
  for (const [first,count] of ranges) {
    if (first > covered) throw Error("逐幀網格缺少新增部件");
    covered = Math.max(covered,first+count);
  }
  if (covered !== points) throw Error("逐幀網格缺少新增部件");
  const encoding = meta.encoding ?? "raw";
  if (!["raw","deflate-xyz-delta"].includes(encoding)) throw Error("逐幀網格編碼無效");
  const revisions = meta.style05Clips ?? [];
  if (!Array.isArray(revisions) || revisions.some(i =>
    !Number.isInteger(i) || !["chr_idle","chr_idle_long"].includes(gltf.animations[i]?.name)))
    throw Error("肩袖修正版片段不符");
  return {url,revisions,points,basePoints,frames,rate,sha256,ranges,replaced,encoding,clips:gltf.animations};
}

// Restore signed 0.1 mm differences along each frame's vertex list.
// Bound the decompressed stream by the verified clip layout.
async function unpackSurface(response,source,expected) {
  if (source.encoding !== "deflate-xyz-delta") return response.arrayBuffer();
  const reader = response.body.pipeThrough(new DecompressionStream("deflate")).getReader();
  const bytes = new Uint8Array(expected);
  let cursor = 0;
  try {
    while (true) {
      const {done,value} = await reader.read();
      if (done) break;
      if (value.length > expected-cursor) throw Error("幀數不符");
      bytes.set(value,cursor);
      cursor += value.length;
    }
  } finally {
    await reader.cancel();
  }
  if (cursor !== expected) throw Error("幀數不符");
  const words = new Int16Array(bytes.buffer);
  const stride = 6 + (source.basePoints ?? source.points)*3;
  for (let i=0; i<words.length; i+=stride) {
    for (let j=i+9; j<i+stride; j++) words[j] += words[j-3];
  }
  return bytes.buffer;
}

function surfaceFile(model, file) {
  if (model.pathname === "/__local_drive__/read") {
    const url = new URL(model);
    const path = model.searchParams.get("path");
    url.searchParams.set("path", path.slice(0,path.lastIndexOf("/") + 1) + "surfaces/" + file);
    return url;
  }
  const url = new URL("surfaces/" + file,model);
  url.search = model.search;
  return url;
}

async function loadSurface(view, source) {
  if (!source || !view.clip) return;
  const index = source.clips.indexOf(view.clip);
  const stride = 12 + 6 * source.points;
  const expected = stride * source.frames[index];
  const label = view.tile.querySelector("figcaption");
  const caption = label.textContent;
  const controller = view.request = new AbortController();
  label.textContent = caption + " · 載入逐幀網格…";
  view.pending = true;
  try {
    const file = source.revisions.includes(index) ? index + ".s05" : index;
    const url = surfaceFile(source.url,file + ".bin");
    const response = await fetch(url,{signal:controller.signal,cache:"no-store"});
    if (!response.ok) throw Error("無法讀取");
    const baseStride = 12 + 6 * source.basePoints;
    const base = await unpackSurface(response,source,baseStride*source.frames[index]);
    if (controller.signal.aborted) return;
    if (base.byteLength !== baseStride*source.frames[index]) throw Error("幀數不符");
    const data = baseStride === stride ? base : new ArrayBuffer(expected);
    if (data !== base) {
      const dst = new Uint8Array(data);
      for (let f=0; f<source.frames[index]; f++)
        dst.set(new Uint8Array(base,f*baseStride,baseStride), f*stride);
    }
    if (source.replaced) {
      const layer = surfaceFile(source.url,file + ".motion.bin");
      const response = await fetch(layer,{signal:controller.signal,cache:"no-store"});
      if (!response.ok) throw Error("缺少物理資料");
      const bytes = await response.arrayBuffer();
      if (controller.signal.aborted) return;
      if (bytes.byteLength !== 6 * source.replaced * source.frames[index]) throw Error("物理資料大小不符");
      const src = new Uint8Array(bytes);
      const dst = new Uint8Array(data);
      let cursor = 0;
      for (let frame=0; frame<source.frames[index]; frame++) {
        for (const [first,count] of source.ranges) {
          dst.set(src.subarray(cursor,cursor+count*6),frame*stride + 12 + first*6);
          cursor += count*6;
        }
      }
    }
    // Authenticate the actual draw data, including every physics override.
    const digest = await crypto.subtle.digest("SHA-256",data);
    if (controller.signal.aborted) return;
    const hash = Array.from(new Uint8Array(digest),byte => byte.toString(16).padStart(2,"0")).join("");
    if (hash !== source.sha256[index]) throw Error("與此版本不符");
    const frames = Array.from({length:source.frames[index]},(_,i) => ({
      center:new Float32Array(data.slice(i*stride,i*stride+12)),
      offsets:new Int16Array(data,i*stride+12,source.points*3),
    }));
    view.surface = {frames,rate:source.rate};
    label.textContent = caption;
  } catch (error) {
    if (controller.signal.aborted) return;
    label.textContent = caption + " · 逐幀網格" + error.message + "，僅顯示 GLB";
  } finally {
    view.pending = false;
  }
}

function poseSurface(entry, surface, sample) {
  const {mesh} = entry;
  const base = mesh.geometry;
  const ids = base.attributes._surface;
  if (!ids || !mesh.visible) return;
  entry.surfaceDraws ||= new Map();
  let draw = entry.surfaceDraws.get(base);
  if (!draw) {
    draw = new THREE.BufferGeometry();
    draw.setIndex(base.index);
    draw.setAttribute("styleRest",base.attributes.position);
    for (const [name,attribute] of Object.entries(base.attributes)) {
      if (!["position","normal","skinWeight","skinIndex","_surface","tangent"].includes(name)) draw.setAttribute(name,attribute);
    }
    for (const name of ["position","normal"]) {
      draw.setAttribute(name,new THREE.BufferAttribute(new Float32Array(ids.count * 3),3).setUsage(THREE.DynamicDrawUsage));
    }
    entry.surfaceDraws.set(base,draw);
  }
  if (draw.userData.sample !== sample) {
    const {center,offsets} = surface.frames[sample];
    const positions = draw.attributes.position;
    const dst = positions.array, map = ids.array;
    for (let i=0,j=0;i<map.length;i++,j+=3) {
      const k = map[i]*3;
      dst[j] = center[0] + offsets[k]*.0001;
      dst[j+1] = center[2] + offsets[k+2]*.0001;
      dst[j+2] = -center[1] - offsets[k+1]*.0001;
    }
    positions.needsUpdate = true;
    if (CharacterStyle05.isYehShirt(mesh,base)) CharacterStyle05.relaxShoulder(base,draw);
    draw.computeVertexNormals();
    draw.userData.sample = sample;
  }
  const original = mesh.material;
  if (entry.surfaceMaterialSource !== original) {
    entry.surfaceMaterial?.dispose();
    entry.surfaceMaterialSource = original;
    entry.surfaceMaterial = original.clone();
    // The thin lining and its outer shell can quantize to the same depth.
    if (original.userData.reviewLining) {
      entry.surfaceMaterial.polygonOffset = true;
      entry.surfaceMaterial.polygonOffsetFactor = 1.5;
      entry.surfaceMaterial.polygonOffsetUnits = 48;
    }
    entry.surfaceMaterial.skinning = entry.surfaceMaterial.morphTargets = entry.surfaceMaterial.morphNormals = false;
  }
  mesh.geometry = draw;
  mesh.material = entry.surfaceMaterial;
  const skinned = mesh.isSkinnedMesh;
  mesh.isSkinnedMesh = false;
  return () => {
    mesh.geometry = base;
    mesh.material = original;
    mesh.isSkinnedMesh = skinned;
  };
}


function clearViews() {
  for (const view of views) {
    view.meshes?.forEach(entry => entry.morphDraws?.forEach(draw => draw.dispose()));
    view.request?.abort();
    for (const entry of view.meshes || []) {
      entry.surfaceDraws?.forEach(draw => draw.dispose());
      entry.surfaceMaterial?.dispose();
    }
    // Shared bindings must be inactive before disposing a multi-clip mixer.
    view.mixer?.stopAllAction();
    view.mixer?.uncacheRoot(view.clone);
    view.skeletons?.forEach(skeleton => skeleton.dispose());
  }
  views = [];
  tiles.replaceChildren();
}

function buildViews() {
  clearViews();
  if (!asset) return;
  const ids = state.motion === "quad" ? four : [state.motion];
  tiles.classList.toggle("quad",ids.length === 4);
  views = ids.map(id => {
    const clip = asset.clips[id] || asset.actualClips.get(id);
    const tile = document.createElement("figure");
    tile.className = "tile";
    tile.dataset.motion = id;
    const label = document.createElement("figcaption");
    label.textContent = motions[id]?.[0] || (clip ? motionDisplayName(clip) : "靜態模型");
    if (clip) label.title = clip.name;
    tile.append(label);
    tiles.append(tile);
    if (!clip && ids.length > 1) {
      const missing = document.createElement("p");
      missing.className = "message";
      missing.textContent = "來源 GLB 缺少此動作";
      tile.append(missing);
      return {tile};
    }
    return {...createView(id,clip),tile};
  });
  for (const view of views) void loadSurface(view,asset.surface);
  clock = 0;
  previousFrame = 0;
  applyVisibility();
}

function updateControls() {
  const clothing = state.layer === "clothes";
  const hair = state.layer === "hair";
  const layerParts = clothing ? {full:["整套服裝"],...garments,...fittingParts,other:["其他衣件"]} : parts;
  for (const [id,button] of Object.entries(buttons).filter(([key]) => key.startsWith("part-"))) {
    const part = id.slice(5);
    button.hidden = !Object.hasOwn(layerParts,part) || (hair && !["full","head"].includes(part));
    const label = (layerParts[part] || garments[part] || parts[part] || ["其他衣件"])[0];
    const unavailable = !asset ? "等待模型載入"
      : clothing && part !== "full" && !asset.garments.has(part) ? "本模型沒有這個衣件"
      : !clothing && parts[part]?.[2].length && !parts[part][2].some(name => asset.bones.has(name)) ? "GLB 缺少對應的骨架節點" : "";
    if (clothing && part !== "full" && !asset?.garments.has(part)) button.hidden = true;
    setButton(id,label,state.part === part,unavailable);
  }
  for (const [id,[label]] of Object.entries(layers)) {
    setButton("layer-"+id,label,state.layer === id,id !== "dressed" && !asset?.layers.has(id) ? "GLB 缺少此分層" : "");
  }
  buttons["motion-rollIdle"].hidden = !asset?.clips.rollIdle;
  for (const [id,[label]] of Object.entries(motions)) {
    setButton("motion-"+id,label,state.motion === id,!asset?.clips[id] ? "GLB 缺少此動作" : "");
  }
  setButton("motion-quad","四動作",state.motion === "quad",!four.some(id => asset?.clips[id]) ? "GLB 缺少四格所需動作" : "");
  $("clipSelect").value = asset?.actualClips.has(state.motion) ? state.motion : "";
  setButton("orbit","自動運鏡",state.orbit,!asset ? "等待模型載入" : "");
  setButton("camera-reset","重設鏡頭",undefined,!asset ? "等待模型載入" : "");
}

const wardrobeLabels = {scarf:"領巾",ribbon:"髮結",hairpin:"髮夾",earrings:"耳飾",cap:"帽子",hood:"帽兜",shirt:"上衣／內搭",undershirt:"短版背心",jacket:"外套",sleeves:"袖件",skirt:"褶裙",shorts:"短褲",waistwrap:"腰繩",belt:"腰帶",bedroll:"睡墊",backpack:"背包",pouch:"腰包",legbag:"腿包",cargo:"工裝袋",watch:"腕帶",gloves:"手套",socks:"襪子",boots:"鞋靴",headphones:"耳機",console:"掌機",charm:"吊飾",cup:"掛杯",gems:"繩網寶石"};
$("wardrobeSlot").onchange = () => {
  $("wardrobeStyle").value = asset?.outfit.get($("wardrobeSlot").value) || "original";
  wardrobeOptions();
  rememberView();
};
$("wardrobeStyle").onchange = () => {
  if (!asset) return;
  const slot = $("wardrobeSlot").value, style = $("wardrobeStyle").value;
  if (asset.model.userData.rainProfile && (state.layer==="body" || state.layer==="hair")) {
    state.layer="dressed"; state.part="full"; zoom=1;
  }
  asset.outfit.set(slot,style);
  for (const entry of asset.meshInfo) {
    if (entry.ownerSlot === slot) asset.outfit.set(entry.slot,style);
  }
  applyVisibility();
  rememberView();
};

function wardrobeOptions() {
  const one = asset?.model.userData.onePieceStyle;
  const joined = one && asset.outfit.get(one.slot) === one.style;
  const slots = $("wardrobeSlot");
  for (const option of slots.options) {
    if (option.value === "bottoms") option.disabled = option.hidden = !!joined;
  }
  if (joined && slots.value === "bottoms") {
    slots.value = one.slot;
    $("wardrobeStyle").value = one.style;
  }
  $("wardrobeStyle").options[1].textContent = one && slots.value === one.slot ? "連身旅行款" : "旅行款";
  return joined;
}

function applyVisibility() {
  const joined = wardrobeOptions();
  const partial = state.layer === "dressed" && asset?.model.userData.rainProfile &&
    ["inner","middle","outer","bottoms","footwear","hands"].some(slot =>
      !(joined && slot==="bottoms") && asset.outfit.get(slot)==="off" && asset.meshInfo.some(e=>e.slot===slot && e.mesh.userData.wardrobeDefault!=="off"));
  for (const view of views.filter(view => view.scene)) {
    view.garmentMeshes = [];
    for (const entry of view.meshes) {
      const {mesh,layer,garment} = entry;
      mesh.visible = state.layer === "dressed" || (layer === state.layer && (layer !== "clothes" || state.part === "full" || garment === state.part));
      if (state.layer === "body" && layer === "hair" && asset.hasWardrobe) mesh.visible = true;
      if (mesh.userData.fittingOnlyLayer) mesh.visible = (partial ? "body" : state.layer) === mesh.userData.fittingOnlyLayer;
      if (mesh.userData.fittingOnlyLayer==="body" && mesh.visible) {
        window.fitCoverage?.(mesh,partial,joined);
      }
      if (entry.coveredBySlot) {
        const uncovered = state.layer === "body" || asset.outfit.get(entry.coveredBySlot) === "off";
        mesh.geometry = uncovered ? entry.uncoveredGeometry : entry.baseGeometry;
      }
      if (entry.slot) {
        const style = joined && entry.slot==="bottoms" ? "alternate"
          : entry.ownerSlot && asset.outfit.get(entry.ownerSlot) === "off"
          ? "off" : asset.outfit.get(entry.slot) || "original";
        const geometry = style === "alternate" ? entry.alternateGeometry : entry.baseGeometry;
        if (!geometry) { mesh.visible = false; continue; }
        if (mesh.geometry !== geometry) entry.samples = undefined;
        mesh.geometry = geometry;
        mesh.material = style === "alternate" ? entry.alternateMaterial : entry.baseMaterial;
        mesh.visible &&= style !== "off";
        if (entry.slot==="hat" && asset.model.userData.rainProfile==="amemori_sumiha") {
          mesh.visible &&= (mesh.userData.wardrobeDefault==="off") === (style==="alternate");
        }
      }
      if (mesh.visible && state.layer === "clothes" && state.part !== "full") {
        view.garmentMeshes.push(entry);
        entry.samples ||= poseSamples(mesh.geometry);
      }
    }
  }
  updateControls();
}

function selectLayer(id) { state.layer = id; state.part = id === "hair" ? "head" : "full"; zoom = 1; applyVisibility(); rememberView(); }
function selectPart(id) { state.part = id; zoom = 1; applyVisibility(); rememberView(); }

async function loadModel(source) {
  const revision = ++loadRevision;
  clearViews();
  disposeWardrobeAsset(asset);
  asset = null;
  updateControls();
  $("modelMessage").hidden = false;
  $("modelMessage").textContent = "載入 3D 模型…";
  let gltf, blobUrl;
  try {
    if (!window.THREE?.GLTFLoader) throw new Error("無法載入 3D 引擎，請確認 vendor 目錄");
    renderer ||= createRenderer();
    const data = await source;
    if (revision !== loadRevision) return;
    if (data instanceof Blob) blobUrl = URL.createObjectURL(data);
    const loader = new THREE.GLTFLoader();
    loader.register(parser => {
      // Keep unequipped pieces available to the wardrobe while ordinary glTF viewers show the authored outfit.
      for (const node of parser.json.nodes || []) {
        const saved = node.extras;
        if (node.mesh === undefined && saved?.wardrobeDefault === "off" && Number.isInteger(saved.wardrobeMeshes?.[0])) {
          node.mesh = saved.wardrobeMeshes[0];
          if (Number.isInteger(saved.wardrobeSkin)) node.skin = saved.wardrobeSkin;
        }
      }
      return {name:"WardrobeDefaults"};
    });
    gltf = await loader.loadAsync(blobUrl || data);
    if (revision !== loadRevision) { disposeModel(gltf.scene); return; }
    const nextAsset = await inspectAsset(gltf);
    if (revision !== loadRevision) { disposeModel(nextAsset.model); nextAsset.variantSources.forEach(disposeModel); nextAsset.meshInfo.forEach(e => e.alternateMaterial?.dispose()); return; }
    nextAsset.surface = surfaceSource(gltf,data);
    nextAsset.limitMouth = gltf.parser.json.asset.extras?.mouthBlendLimit === 1;
    const cycles = gltf.parser.json.asset.extras?.cyclicClips;
    if (!nextAsset.surface && Array.isArray(cycles)) nextAsset.cycles = new Set(cycles);
    renderer.toneMapping = nextAsset.surface ? THREE.ACESFilmicToneMapping : THREE.NoToneMapping;
    renderer.toneMappingExposure = nextAsset.surface ? .85 : 1;
    asset = nextAsset;
    const slots = [...new Set(asset.meshInfo.map(e => e.slot).filter(Boolean))];
    if (asset.model.userData.rainProfile) {
      // A cap may replace the authored hair ornaments in the same head slot.
      for (const entry of asset.meshInfo) {
        if (entry.slot && entry.mesh.userData.wardrobeDefault !== "off") asset.outfit.delete(entry.slot);
      }
    }
    asset.defaultOutfit = new Map(asset.outfit);
    if (asset.model.userData.rainProfile && slots.includes("bottoms")) {
      const order = Object.keys(fittingParts);
      slots.sort((a,b) => order.indexOf(a)-order.indexOf(b));
    }
    const labels = new Map(asset.meshInfo.filter(entry => entry.slotLabel).map(entry => [entry.slot,entry.slotLabel]));
    $("wardrobeSlot").replaceChildren(...slots.map(id => new Option(wardrobeLabels[id] || labels.get(id) || id,id)));
    const saved = preferences.versions[currentKey];
    for (const [slot,style] of Object.entries(saved?.outfit || {})) {
      if (slots.includes(slot) && ["original","alternate","off"].includes(style)) asset.outfit.set(slot,style);
    }
    if (slots.includes(saved?.slot)) $("wardrobeSlot").value = saved.slot;
    $("wardrobeStyle").value = asset.outfit.get($("wardrobeSlot").value) || "original";
    $("wardrobeTools").hidden = !slots.length;
    $("clipTools").hidden = !asset.actualClips.size;
    fillSelect($("clipSelect"),"選擇片段",[["",[...asset.actualClips].map(([id,clip]) => [id,clip.name ? motionDisplayName(clip) : "未命名片段 · " + id])]]);
    if (state.layer !== "dressed" && !asset.layers.has(state.layer)) {
      state.layer = "dressed";
      state.part = "full";
    }
    if (state.layer === "clothes" && !asset.garments.has(state.part)) state.part = "full";
    if (state.layer !== "clothes" && parts[state.part]?.[2].length && !parts[state.part][2].some(name => asset.bones.has(name))) state.part = "full";
    if (state.motion !== "quad" && !asset.clips[state.motion] && !asset.actualClips.has(state.motion)) state.motion = "quad";
    if (state.motion === "quad" && !four.some(id => asset.clips[id])) {
      state.motion = asset.clips.idle ? "idle" : asset.actualClips.keys().next().value || "static";
    }
    orbitStarted = 0;
    buildViews();
    $("modelMessage").hidden = true;
    if (!frame) frame = requestAnimationFrame(draw);
  } catch (error) {
    if (revision !== loadRevision) return;
    clearViews();
    if (gltf) disposeModel(gltf.scene);
    asset = null;
    updateControls();
    $("modelMessage").textContent = "3D 模型載入失敗。 " + error.message;
    console.error(error);
  } finally {
    if (blobUrl) URL.revokeObjectURL(blobUrl);
  }
}

function resetCamera() { alignedCamera = false; yaw = pitch = 0; zoom = 1; orbitStarted = clock; rememberView(); }
// Clones of the same asset have identical bone and mesh order. Capture local
// transforms so rotations follow the shortest arc without shortening limbs.
function snapshotPose(view, camera = false) {
  const pose = {
    bones: Array.from(view.bones.values(), bone => ({
      position: bone.position.clone(), quaternion: bone.quaternion.clone(), scale: bone.scale.clone()
    })),
    weights: view.meshes.map(({mesh}) => mesh.morphTargetInfluences?.slice())
  };
  if (camera) {
    pose.eye = view.camera.position.clone();
    pose.facing = view.camera.quaternion.clone();
  }
  return pose;
}

function blendPose(view, pose, amount) {
  const rotation = new THREE.Quaternion();
  let i = 0;
  for (const bone of view.bones.values()) {
    const target = pose.bones[i++];
    bone.position.lerp(target.position, amount);
    if (amount === 1) bone.quaternion.copy(target.quaternion);
    else {
      // Float32 keys can have length just above one. Without normalization
      // slerp can mistake distinct, near-parallel rotations for identical keys.
      rotation.copy(target.quaternion).normalize();
      bone.quaternion.normalize().slerp(rotation, amount);
    }
    bone.scale.lerp(target.scale, amount);
  }
  view.meshes.forEach(({mesh}, index) => {
    const source = pose.weights[index];
    if (!source) return;
    const values = mesh.morphTargetInfluences;
    for (let j = 0; j < source.length; j++) values[j] += (source[j] - values[j]) * amount;
  });
}

function smoothMotion(t) {
  return t * t * (3 - 2 * t);
}

const switchSeconds = .20;
const recoverySeconds = .24;

function sampleMotion(view, elapsed) {
  // The mixer skips unchanged tracks. Restore their unblended values first.
  if (view.rawPose) {
    blendPose(view, view.rawPose, 1);
    view.rawPose = null;
  }
  const {clip, mixer} = view;
  const duration = clip.duration;
  const periodic = asset.cycles.has(clip.name);
  const time = Math.max(0, elapsed - (view.leadIn || 0));
  const phase = duration > 0 ? time % (periodic ? duration : duration + 2 * recoverySeconds) : 0;
  const action = mixer.existingAction(clip);
  function seek(t) {
    action.paused = false;
    action.enabled = true;
    mixer.setTime(t);
    // In the preview the camera follows planar travel. Use that same frame
    // of reference when mixing a travelling roll with an in-place pose.
    if (view.root?.name === "Root" && !periodic && /roll|_dash|dodge_miss/i.test(clip.name)) {
      view.root.position.x = view.restRootLocal.x;
      view.root.position.z = view.restRootLocal.z;
    }
  }
  if (phase > duration) {
    if (!asset.neutralPose) {
      const idle = createView("idle", asset.clips.idle);
      idle.mixer.setTime(0);
      asset.neutralPose = snapshotPose(idle);
      idle.mixer.uncacheRoot(idle.clone);
      idle.skeletons.forEach(skeleton => skeleton.dispose());
    }
    const u = (phase - duration) / recoverySeconds;
    seek(u < 1 ? duration : 0);
    view.rawPose = snapshotPose(view);
    blendPose(view, asset.neutralPose, smoothMotion(1 - Math.abs(1 - u)));
  } else {
    // Match the zero velocity at both ends of the recovery blend.
    const edge = Math.min(.06, duration / 2);
    const gap = Math.min(phase, duration - phase);
    if (!periodic && gap < edge) {
      const u = gap / edge;
      const eased = gap * u * (2 - u);
      seek(phase < edge ? eased : duration - eased);
    } else seek(phase);
  }
  if (view.transition && elapsed >= switchSeconds) view.transition = null;
  if (view.transition) {
    view.rawPose ||= snapshotPose(view);
    blendPose(view, view.transition, 1 - smoothMotion(elapsed / switchSeconds));
  }
}

function clipTime(view, elapsed) {
  if (view.clip.duration <= 0) return 0;
  if (view.id !== "squat" || view.clip.name.toLowerCase() !== "chr_getup") return elapsed % view.clip.duration;
  // The earlier getup frames start on the floor. Retrace only its final squat-to-standing phase.
  const phaseStart = view.clip.duration * 18/29;
  const phase = (elapsed % 2.8) / 2.8;
  const position = (1 + Math.cos(phase * Math.PI * 2)) / 2;
  return phaseStart + position * (view.clip.duration - phaseStart);
}

const fallRecoveryClips = new Set(["chr_knockdown", "chr_defeated", "chr_getup"]);
const fallRecoveryAnchors = ["Head", "Hips", "LeftHand", "RightHand", "LeftFoot", "RightFoot"];

function frameCamera(view, aspect, sample) {
  const roll = view.clip && (view.clip === asset.clips.roll || view.clip === asset.clips.rollIdle || /^chr_(?:crouch_roll|roll_dodge_(?:left|right|backward))$/.test(view.clip.name));
  const jump = view.clip && (view.clip === asset.clips.jump || view.clip.name === "Run to jump" || /^chr_(?:crouch_jump|jump_(?:forward|backward|left|right))$/.test(view.clip.name));
  const squat = view.clip && view.clip === asset.clips.squat;
  const center = asset.center.clone();
  const point = new THREE.Vector3();
  const bounds = new THREE.Box3();
  const [,,anchors,span] = parts[state.part] || parts.full;
  let size = asset.height * span;
  if (view.garmentMeshes.length) {
    for (const {mesh,samples} of view.garmentMeshes) {
      for (const index of samples) {
        point.fromBufferAttribute(mesh.geometry.attributes.position,index);
        if (mesh.isSkinnedMesh) mesh.boneTransform(index,point);
        bounds.expandByPoint(point.applyMatrix4(mesh.matrixWorld));
      }
    }
  } else {
    let focusBones = anchors;
    if (state.layer === "hair") focusBones = ["Head"];
    else if (state.part === "full" && (fallRecoveryClips.has(view.clip?.name) || /^chr_(?:swim|dive|fly|climb)_/.test(view.clip?.name))) focusBones = fallRecoveryAnchors;
    for (const name of focusBones) {
      const bone = view.bones.get(name);
      if (bone) bounds.expandByPoint(bone.getWorldPosition(point));
    }
  }
  if (!bounds.isEmpty()) {
    bounds.getCenter(center);
    const depth = bounds.getSize(point);
    size = view.garmentMeshes.length
      ? Math.max(asset.height * .13,depth.length() * 1.19)
      : Math.max(size,depth.length() + asset.height * .19);
    if (!view.garmentMeshes.length && (state.part === "head" || state.layer === "hair")) center.y += asset.height * .065;
    if (!view.garmentMeshes.length && state.part === "feet") center.y -= asset.height * .015;
  } else if (view.root && (roll || /(?:_dash(?:_[lr])?|_dodge_miss)$/.test(view.clip?.name))) {
    // Pan with the actual horizontal displacement, without copying the hip's tumble.
    view.root.getWorldPosition(point).sub(view.restRoot);
    center.x += point.x;
    center.z += point.z;
  } else if (squat) {
    size *= 1.11;
  } else if (jump) {
    center.y += asset.height * .19;
    size *= 1.36;
  }
  if (view.surface && state.layer === "dressed" && state.part === "full") {
    // Keep the existing camera steady inside a margin. The bake centre includes
    // the hat and soles, which the head and foot joints alone cannot frame.
    const [x,y,z] = view.surface.frames[sample].center;
    if (/_dash(?:_[lr])?$/.test(view.clip.name)) size *= 1.08;
    const margin = asset.height * .05;
    center.x = clamp(center.x,x-margin,x+margin);
    center.z = clamp(center.z,-y-margin,-y+margin);
    if (!jump) center.y = clamp(center.y,z-margin,z+margin);
  }
  const {camera} = view;
  const azimuth = (roll && !alignedCamera ? 1.07 : .27) + yaw + (state.orbit ? (clock-orbitStarted) * .48 : 0);
  const elevation = clamp(.10 + pitch + (state.orbit ? .12 * Math.sin((clock-orbitStarted)*.8) : 0),-1.40,1.40);
  const distance = size / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov/2)) * clamp(aspect,.12,1)) * 1.19 / zoom;
  camera.aspect = aspect;
  camera.updateProjectionMatrix();
  camera.position.set(Math.sin(azimuth)*Math.cos(elevation),Math.sin(elevation),Math.cos(azimuth)*Math.cos(elevation)).multiplyScalar(distance).add(center);
  camera.lookAt(center);
}

function draw(now) {
  frame = requestAnimationFrame(draw);
  if (!views.some(view => view.pending)) clock += previousFrame ? advancePlayback(Math.min(.2,(now-previousFrame) / 1000)) : 0;
  previousFrame = now;
  updatePlayback?.();
  if (!renderer || !asset || focus === "reference") return;
  const {width,height,left,bottom} = stage.getBoundingClientRect();
  if (width < 2 || height < 2) return;
  const screen = renderer.getSize(new THREE.Vector2());
  if (screen.x !== Math.floor(width) || screen.y !== Math.floor(height)) renderer.setSize(Math.floor(width),Math.floor(height),false);
  renderer.setScissorTest(false);
  renderer.clear();
  renderer.setScissorTest(true);
  for (const view of views) {
    if (!view.scene || view.pending) continue;
    const rect = view.tile.getBoundingClientRect();
    if (rect.width < 2 || rect.height < 2) continue;
    let sample;
    if (view.clip && asset.cycles) {
      sampleMotion(view, clock);
    } else if (view.clip) {
      const action = view.mixer.existingAction(view.clip);
      action.paused = false;
      action.enabled = true;
      let time = clipTime(view,clock);
      // Bone rotations follow arcs. Mixing world-space vertices on a chord would
      // shrink fast turns and separate a rigid hat from the rotating head.
      if (view.surface) {
        sample = clamp(Math.round(time * view.surface.rate),0,view.surface.frames.length-1);
        time = sample / view.surface.rate;
      }
      view.mixer.setTime(time);
    }
    view.clone.updateMatrixWorld(true);
    frameCamera(view,rect.width / rect.height,sample);
    if (view.transition && !alignedCamera) {
      const previous = 1 - smoothMotion(clock / switchSeconds);
      view.camera.position.lerp(view.transition.eye, previous);
      view.camera.quaternion.slerp(view.transition.facing, previous);
    }
    view.drawn = true;
    renderer.setViewport(rect.left-left,bottom-rect.bottom,rect.width,rect.height);
    renderer.setScissor(rect.left-left,bottom-rect.bottom,rect.width,rect.height);
    const restoreMouth = asset.limitMouth && prepareMouthDraw(view);
    const restores = [];
    try {
      for (const entry of view.meshes) {
        const restore = (view.surface && poseSurface(entry,view.surface,sample)) || prepareMorphDraw(entry);
        if (restore) restores.push(restore);
      }
      if (!creatureId.test(selectedSubject || "")) view.clone.traverseVisible(mesh => CharacterStyle05.apply(mesh, selectedSubject));
      renderer.render(view.scene,view.camera);
    } finally {
      for (const restore of restores) restore();
      if (restoreMouth) restoreMouth();
    }
  }
}
stage.addEventListener("wheel", event => {
  if (!asset) return;
  event.preventDefault();
  zoom = clamp(zoom * Math.exp(-event.deltaY * .002),.5,5);
  rememberView();
}, {passive:false});
pointerDrag(stage, event => {
  if (!asset) return false;
  modelDrag = [event.clientX,event.clientY];
  return true;
}, event => {
  yaw -= (event.clientX-modelDrag[0]) * .009;
  pitch = clamp(pitch + (event.clientY-modelDrag[1]) * .008,-1.38,1.30);
  modelDrag = [event.clientX,event.clientY];
  rememberView();
});
stage.addEventListener("dblclick",resetCamera);

const character = $("subjectSelect"), version = $("version");
const reviewQuery = new URLSearchParams(location.search);
const requestedSubject = reviewQuery.get("character");
const embedded = reviewQuery.get("desk") === "1" && window.parent !== window;
let requestedPackage = embedded ? reviewQuery.get("package") : null;
const validSubject = id => isCharacter(id) || (embedded && creatureId.test(id) && !lodName.test(id));
const subjectHint = embedded ? "選擇角色／宙獸" : "選擇角色";
if (embedded) {
  $("viewerTitle").textContent = "成果審查台";
  $("subjectLabel").textContent = "角色／宙獸";
}
let requestedVersion = reviewQuery.get("version");
let selectedSubject = requestedSubject || (embedded ? "" : preferences.subject) || "";
const options = new Map();
let localSources = [];
const importedModels = new Map();
let currentKey = "", reviewWindow = embedded ? window.parent : window.opener, reviewPoll;
let baseReferences = {}, fileRevision = 0;
function rememberView() {
  if (!currentKey) return;
  const saved = preferences.versions[currentKey] ||= {};
  saved.view = state.view;
  if (asset) Object.assign(saved,{
    part:state.part, layer:state.layer, motion:state.motion, orbit:state.orbit,
    yaw, pitch, zoom, alignedCamera, slot:$("wardrobeSlot").value, outfit:Object.fromEntries(asset.outfit),
  });
  scheduleSave();
}
function restoreView(key) {
  const saved = preferences.versions[key] || {};
  Object.assign(state,defaults,{
    part:[parts,garments,{other:true}].some(group => Object.hasOwn(group,saved.part)) ? saved.part : defaults.part,
    layer:Object.hasOwn(layers,saved.layer) ? saved.layer : defaults.layer,
    motion:typeof saved.motion === "string" && (saved.motion === "quad"
      || Object.hasOwn(motions,saved.motion) || saved.motion.startsWith("clip:")) ? saved.motion : defaults.motion,
    view:Object.hasOwn(referenceViews,saved.view) ? saved.view : defaults.view,
    orbit:saved.orbit === true,
  });
  alignedCamera = saved.alignedCamera === true;
  yaw = number(saved.yaw,0);
  pitch = clamp(number(saved.pitch,0),-1.38,1.30);
  zoom = clamp(number(saved.zoom,1),.5,5);
}
const temporaryRefs = [];
const reviewUrl = new URL("index.html",location.href);
const labels = {ok:"已通過",approved:"已通過",provisional:"暫時採用"};
const repoFile = path => path.split("/").map(encodeURIComponent).join("/");

function reviewServices() {
  if (!reviewWindow) return null;
  try {
    const href = new URL(reviewWindow.location.href);
    const expectedPath = reviewUrl.pathname;
    if (href.origin !== reviewUrl.origin || ![expectedPath,expectedPath.replace(/index\\.html$/,"")].includes(href.pathname)) return null;
    return {
      forge:reviewWindow.COSMI_FORGE,
      drive:reviewWindow.COSMI_DRIVE,
      selector:reviewWindow.COSMI_MODEL_REVIEW,
      status:reviewWindow.document.getElementById("driveStatus"),
      authorized:reviewWindow.document.getElementById("driveApp")?.hidden === false,
    };
  } catch {
    return null;
  }
}

function connectDrive() {
  if (location.protocol === "file:") {
    sourceNote("請由成果審查台開啟展示，以連結 Drive。");
    return;
  }
  if (!reviewWindow || reviewWindow.closed || !reviewServices()) {
    reviewWindow = window.open(reviewUrl.href,"_blank");
  } else {
    reviewWindow.focus();
  }
  if (!reviewWindow) {
    sourceNote("瀏覽器封鎖新分頁。請由成果審查台開啟展示。");
    return;
  }
  startDrivePoll();
  updateVersions();
}

function startDrivePoll() {
  if (reviewPoll) clearInterval(reviewPoll);
  if (reviewWindow) reviewPoll = setInterval(() => {
    if (reviewWindow.closed) {
      reviewWindow = null;
      clearInterval(reviewPoll);
      reviewPoll = null;
    }
    selectAvailable(false,false);
  },1500);
}

function sourceNote(message) {
  $("sourceNote").hidden = !message;
  $("sourceNote").textContent = message;
}

function fillSelect(select, hint, groups) {
  const signature = JSON.stringify(groups);
  if (select.dataset.signature === signature) return;
  select.dataset.signature = signature;
  const placeholder = new Option(hint,"");
  placeholder.disabled = true;
  select.replaceChildren(placeholder);
  for (const [label,entries] of groups) {
    if (!entries.length) continue;
    const group = label ? document.createElement("optgroup") : select;
    if (label) group.label = label;
    for (const [key,text] of entries) group.append(new Option(text,key));
    if (label) select.append(group);
  }
}
function updateVersions() {
  const services = reviewServices();
  const remote = services?.authorized ? services.forge?.characterSkillSources?.(embedded) || [] : [];
  const local = localSources.filter(item => validSubject(item.subject) && typeof item.version === "string"
      && versionId.test(item.version) && (!item.snapshot || versionId.test(item.snapshot)))
    .map(item => [(item.origin === "backup" ? "backup:" + item.backup + ":" : (item.origin || "local") + ":") + item.subject + ":" + item.version + (item.snapshot ? ":" + item.snapshot : ""),{
      ...item,label:item.snapshot ? item.version + " / " + item.snapshot
        : item.backup ? item.version + " · " + item.backup : item.version,
    }]);
  const drive = remote.filter(({pkg,subject}) => validSubject(subject) && typeof pkg.id === "string" && pkg.id)
    .map(({pkg,subject,images}) => [(pkg.driveFolderId ? "drive:" + pkg.driveFolderId : "package") + ":" + pkg.id,{
      pkg,subject,images,label:[pkg.stage,pkg.id,labels[pkg.status]].filter(Boolean).join(" · "),
    }]).sort((a,b) => a[1].label.localeCompare(b[1].label));
  const manual = [...importedModels.values()].map(item => [item.key,{...item,label:item.version}]);
  const groups = [["本機候選",local.filter(([,item]) => !item.origin || item.origin === "local")],
    ["掛載 Drive",local.filter(([,item]) => item.origin === "mounted")],["Drive",drive],
    ["Drive 交接備份",local.filter(([,item]) => item.origin === "backup")],["手動匯入",manual]];
  options.clear();
  for (const [,entries] of groups) for (const [key,item] of entries) options.set(key,item);
  const subjects = [...new Set([...options.values()].map(item => item.subject))].sort();
  if (validSubject(selectedSubject) && !subjects.includes(selectedSubject)) subjects.push(selectedSubject);
  const subjectOptions = list => list.map(id => [id,characterLabel(id)]);
  fillSelect(character,subjectHint,embedded
    ? [["角色",subjectOptions(subjects.filter(isCharacter))],["宙獸",subjectOptions(subjects.filter(id => creatureId.test(id)))]]
    : [["",subjectOptions(subjects)]]);
  character.value = subjects.includes(selectedSubject) ? selectedSubject : "";
  const visibleGroups = groups.map(([group,items]) =>
    [group,items.filter(([,item]) => item.subject === selectedSubject).map(([key,item]) => [key,item.label])]);
  fillSelect(version,"選擇版本",visibleGroups);
  version.value = options.get(currentKey)?.subject === selectedSubject ? currentKey : "";
  version.disabled = !visibleGroups.some(([,items]) => items.length);
  const synced = services?.status?.textContent || "";
  $("connect-drive-status").textContent = drive.length ? "Drive " + drive.length + " 版"
    : embedded && local.some(([,item]) => item.origin === "mounted") ? "Drive 已掛載"
    : services?.authorized ? (synced.startsWith("Drive 正在") ? "Drive 載入中" : "Drive 未列出可展示版本")
    : "Drive 尚未連結";
}

function referenceRole(path) {
  // The legacy pipeline step can appear before or after the actual view tag.
  const name = path.split("/").pop().replace(/\.[^.]+$/,"")
    .replace(/(?:^|[_. -])01[_. -]portrait(?=$|[_. -])/gi,"_");
  const tag = pattern => new RegExp("(?:^|[_. -])(?:" + pattern + ")(?:[_. -]|$)","i").test(name);
  if (/立[繪绘]|主[圖图]/.test(name) || tag("hero|main|key[_. -]?art|portrait|splash[_. -]?art")) return "";
  if (tag("turnaround|(?:multi|three|four|[234])(?:[_. -]?views?)|[三四多]視(?:圖)?|轉面(?:圖)?")) return "turnaround";
  if (tag("3quarter|three[_. -]?quarter|3q|斜側面?|四分之三")) return "oblique";
  if (tag("side|profile|側面(?:圖)?|側視(?:圖)?")) return "side";
  if (tag("back|rear|背面(?:圖)?|背視(?:圖)?")) return "back";
  if (tag("front(?:[_. -]?view)?|正面(?:圖)?|正視(?:圖)?")) return "front";
  return "";
}
function referenceMap(items, pathOf, urlFor) {
  const found = {};
  for (const item of items) {
    const view = referenceRole(pathOf(item));
    if (Object.hasOwn(referenceViews,view) && !found[view]) {
      const url = urlFor(item);
      if (url) found[view] = url;
    }
  }
  return found;
}
function useReferences(next) {
  refs = next;
  if (!refs[state.view]) state.view = Object.keys(referenceViews).find(id => refs[id]) || "front";
  showImage();
}
function localReferences(item, revision) {
  return referenceMap(item.references, image => image.path, ({path,origin}) =>
    origin === "drive" ? mountedFile(path) : repoFile(path) + (revision == null ? "" : "?v=" + revision));
}
async function remoteModel(pkg) {
  const services = reviewServices();
  if (!services?.authorized || !services.selector || (pkg.driveFolderId && !services.drive)) throw new Error("請先連結成果審查台的 Drive。");
  const {buffer} = await services.selector.readFourFormGlb(pkg,services.drive);
  return new Blob([buffer],{type:"model/gltf-binary"});
}
function chooseVersion(key, force = false) {
  const item = options.get(key);
  if (!item || (!force && currentKey === key)) return;
  currentKey = key;
  selectedSubject = item.subject;
  preferences.subject = selectedSubject;
  preferences.selection[selectedSubject] = key;
  scheduleSave();
  restoreView(key);
  const isDrive = Boolean(item.pkg);
  const revision = force ? Date.now() : item.revision;
  sourceNote(isDrive ? [item.pkg.driveFolderId ? "Drive" : "本機交付包",labels[item.pkg.status]].filter(Boolean).join(" · ")
    : item.origin === "mounted" ? "掛載 Drive"
    : item.origin === "backup" ? "Drive 交接備份 · 讀取時驗證 SHA-256"
    : item.model ? "手動匯入" : "本機候選");
  baseReferences = item.model ? {} : isDrive
    ? referenceMap(item.images, image => image.path, image => image.url) : localReferences(item,revision);
  const refRequest = ++fileRevision;
  useLocalImages([]);
  void storedFiles("references:" + key).then(images => {
    if (fileRevision === refRequest && images) useLocalImages(images);
  });
  updateVersions();
  const source = item.model || (isDrive ? remoteModel(item.pkg)
    : item.origin === "mounted" ? mountedFile(item.path) + "&v=" + revision
    : item.origin === "backup" ? "/__local_review__/character-backup?" + new URLSearchParams({
      backup:item.backup, path:item.path, v:revision,
    })
    : repoFile(item.path) + "?v=" + revision);
  void loadModel(source);
}
async function refreshLocal() {
  if (!localReview) return true;
  try {
    const response = await fetch("/__local_review__/character-candidates",{cache:"no-store"});
    if (!response.ok) throw Error("無法讀取本機候選清單");
    const {candidates,workbench} = await response.json();
    localSources = candidates;
    const standalone = workbench === false;
    buttons["connect-drive"].hidden = standalone || embedded;
    $("connect-drive-status").hidden = standalone;
    return true;
  } catch {
    return false;
  }
}
function clearSelection(message) {
  ++loadRevision;
  ++fileRevision;
  clearViews();
  disposeWardrobeAsset(asset);
  asset = null;
  currentKey = "";
  sourceNote("");
  baseReferences = {};
  useLocalImages([]);
  updateControls();
  $("modelMessage").hidden = false;
  $("modelMessage").textContent = message;
}
function selectAvailable(force = false, fallback = true) {
  updateVersions();
  if (requestedPackage) {
    const target = [...options].find(([,item]) => item.pkg?.id === requestedPackage);
    if (target) {
      requestedPackage = null;
      chooseVersion(target[0],force);
    } else if (fallback) clearSelection("等待指定的交付版本…");
    return;
  }
  if (embedded && !selectedSubject) {
    if (fallback) clearSelection("請選擇角色或宙獸。");
    return;
  }
  if (requestedVersion) {
    const key = requestedVersion;
    requestedVersion = null;
    if (options.get(key)?.subject === selectedSubject) {
      chooseVersion(key,force);
      return;
    }
    clearSelection("此連結指定的角色版本未列出，請從版本選單選取。");
    return;
  }
  const remembered = preferences.selection[selectedSubject];
  const active = options.get(currentKey);
  if (active?.subject === selectedSubject) {
    if (force) chooseVersion(currentKey,true);
    return;
  }
  if (options.get(remembered)?.subject === selectedSubject) {
    chooseVersion(remembered,force);
    return;
  }
  if (!embedded && remembered?.startsWith("drive:") && !force) {
    clearSelection("上次選擇的 Drive 版本尚未列出，請連結 Drive 或選取其他版本。");
    return;
  }
  if (!fallback && (!embedded || !selectedSubject)) return;
  const available = [...options].filter(([,item]) => !selectedSubject || item.subject === selectedSubject);
  const latest = available.find(([,item]) => !item.snapshot) || available[0];
  if (latest) chooseVersion(latest[0],force);
  else clearSelection(selectedSubject ? "找不到符合命名規則的角色版本。"
    : "請選擇 Drive 版本，或選取本機 GLB。");
}
async function refreshVersions(force = false) {
  if (!await refreshLocal()) {
    sourceNote("無法更新本機候選清單。");
    if (!currentKey) $("modelMessage").textContent = "無法讀取本機候選清單。";
    return;
  }
  selectAvailable(force);
}
character.addEventListener("change",() => {
  requestedPackage = null;
  selectedSubject = character.value;
  preferences.subject = selectedSubject;
  scheduleSave();
  selectAvailable();
});
version.addEventListener("change",() => chooseVersion(version.value));

function manualFile(model) {
  const subject = model?.name?.replace(/\.glb$/,"");
  if (!model?.name?.endsWith(".glb") || !validSubject(subject)) return null;
  const version = "import-" + model.lastModified + "-" + model.size;
  return {key:"file:" + subject + ":" + version,subject,version,model};
}
$("files").addEventListener("change", event => {
  const files = [...event.target.files];
  event.target.value = "";
  const model = files.find(file => /\.glb$/i.test(file.name));
  const images = files.filter(file => file.type.startsWith("image/"));
  if (model) {
    const item = manualFile(model);
    if (!item) { sourceNote("請選取標準檔名 <角色ID>.glb 的完整模型。"); return; }
    importedModels.set(item.key,item);
    void storedFiles(item.key,model);
    if (images.length) void storedFiles("references:" + item.key,images);
    updateVersions();
    chooseVersion(item.key,true);
  } else if (images.length && currentKey) {
    ++fileRevision;
    void storedFiles("references:" + currentKey,images);
    useLocalImages(images);
  }
});
function useLocalImages(images) {
  temporaryRefs.splice(0).forEach(url => URL.revokeObjectURL(url));
  const local = referenceMap(images,file => file.name,file => {
    const url = URL.createObjectURL(file);
    temporaryRefs.push(url);
    return url;
  });
  useReferences({...baseReferences,...local});
}

const driveState = document.createElement("span");
driveState.id = "connect-drive-status";
driveState.style.cssText = "color:var(--muted);font-size:.78rem";
driveState.setAttribute("role","status");
$("sourceTools").append(driveState);
iconButton("sourceTools","connect-drive","開啟成果審查台以連結 Drive","drive",connectDrive);
buttons["connect-drive"].hidden = embedded;
iconButton("sourceTools","refresh-sources","重新掃描並重讀目前版本","reset",() => refreshVersions(true));
iconButton("sourceTools","open","選取本機 GLB 與各角度參考圖","folder",() => $("files").click());
for (const [id,[label,icon]] of Object.entries(referenceViews)) {
  iconButton("views","view-"+id,label,icon,() => { state.view = id; showImage(); rememberView(); },false);
  buttons["view-"+id].textContent = label;
}
for (const [id,[label,icon]] of Object.entries({...parts,...garments,...fittingParts,other:["其他衣件","clothes"]})) {
  iconButton("parts","part-"+id,label,icon,() => selectPart(id),false);
}
for (const [id,[label,icon]] of Object.entries(layers)) iconButton("layers","layer-"+id,label,icon,() => selectLayer(id),false);
for (const [id,[label,icon]] of Object.entries({...motions,quad:["四動作","quad"]})) {
  iconButton("motions","motion-"+id,label,icon,() => selectMotion(id),false);
}
$("clipSelect").addEventListener("change",() => selectMotion($("clipSelect").value));
iconButton("cameraTools","orbit","自動運鏡","orbit",() => {
  if (state.orbit) yaw += (clock-orbitStarted) * .48;
  orbitStarted = clock;
  state.orbit = !state.orbit;
  updateControls();
  rememberView();
},false);
iconButton("cameraTools","camera-reset","重設鏡頭","reset",resetCamera);
for (const [side,icon] of [["reference","left"],["model","right"]]) {
  iconButton("splitTools","split-"+side,"展開",icon,() => { focus = focus === side ? "" : side; updateSplit(); },false);
}
updateSplit();
showImage();
updateControls();
updateVersions();
async function initializeSources() {
  const range = globalThis.IDBKeyRange?.bound("file:","file:\uffff");
  const models = range && await storedFiles(range);
  if (!range) storageWarning();
  for (const model of models || []) {
    const item = manualFile(model);
    if (item && !importedModels.has(item.key)) importedModels.set(item.key,item);
  }
  await refreshVersions();
  startDrivePoll();
}
void initializeSources();
