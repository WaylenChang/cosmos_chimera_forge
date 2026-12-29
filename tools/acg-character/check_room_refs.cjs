// Probe one disposable tab on an existing dedicated Chrome instance.
const [roomPort, debugPort, subject] = process.argv.slice(2);
function origin(port) {
  if (!/^\d+$/.test(port) || +port < 1 || +port > 65535) throw Error("Invalid port");
  return "http://127.0.0.1:" + port;
}
const room = origin(roomPort), debug = origin(debugPort);
if (!/^chr_protagonist_[a-z_]+$/.test(subject)) throw Error("Invalid subject");

async function probe() {
  const response = await fetch(debug + "/json/new?about:blank", {method: "PUT"});
  if (!response.ok) throw Error("Cannot create a review tab");
  const tab = await response.json();
  let ws;
  try {
    const endpoint = new URL(tab.webSocketDebuggerUrl);
    if (endpoint.protocol !== "ws:" || endpoint.host !== new URL(debug).host) throw Error("Wrong CDP endpoint");
    ws = new WebSocket(endpoint);
    await new Promise((resolve, reject) => {
      ws.onopen = resolve;
      ws.onerror = () => reject(Error("Cannot connect to CDP"));
    });
    let sequence = 0;
    function send(method, params) {
      const id = ++sequence;
      return new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(Error(method + " timed out")), 12000);
        ws.onmessage = event => {
          const msg = JSON.parse(event.data);
          if (msg.id !== id) return;
          clearTimeout(timer);
          if (msg.error) reject(Error(msg.error.message));
          else resolve(msg.result);
        };
        ws.send(JSON.stringify({id, method, params}));
      });
    }
    const key = "local:" + subject + ":astra_fit";
    const url = room + "/character-skill-demo.html?character=" + subject + "&version=" + key;
    const navigation = await send("Page.navigate", {url});
    if (navigation.errorText) throw Error(navigation.errorText);
    const expression = `(async () => {
      if (typeof asset === "undefined" || !asset?.actualClips.has("clip:study:chr_sleeve_cycle")
          || currentKey !== "${key}" || views[0]?.bones.size !== 276) return null;
      for (const [slot, suffix] of Object.entries({front:"front", oblique:"3quarter", side:"side", back:"back"})) {
        const name = "${subject}_01_portrait_" + suffix + ".png";
        if (baseReferences[slot] !== name) throw Error("Wrong reference mapping: " + slot);
        const img = new Image();
        img.src = name;
        await img.decode();
      }
      const front = new URL(baseReferences.front, location.href).href;
      const visible = [...document.images].find(img => img.currentSrc === front &&
        img.naturalWidth && img.offsetWidth && img.offsetHeight && getComputedStyle(img).visibility === "visible");
      return visible ? [currentKey, asset.actualClips.size, visible.naturalWidth] : null;
    })()`;
    const deadline = Date.now() + 40000;
    while (Date.now() < deadline) {
      await new Promise(resolve => setTimeout(resolve, 250));
      const result = await send("Runtime.evaluate", {expression, awaitPromise:true, returnByValue:true});
      if (result.exceptionDetails) throw Error(result.result.description || result.exceptionDetails.text);
      if (result.result.value) {
        console.log("Mounted. Four portraits decoded, front displayed.", result.result.value);
        return;
      }
    }
    throw Error("Missing mount, sleeve data or visible front reference");
  } finally {
    ws?.close();
    await fetch(debug + "/json/close/" + tab.id);
  }
}
probe().catch(error => { console.error(error); process.exitCode = 1; });
