"""Rebuild or verify the isolated Amemori body player against rain82cpack."""
import argparse
import json
from pathlib import Path
from hashlib import sha256
from stage_strap76 import BASE

source = BASE / "rain82cpack"
name = "rain82body83"
target = BASE / name
model = "amemori_sumiha.glb"


def build():
    pins = json.loads((source / "review/served.json").read_bytes())
    for file in ("studio.js", model):
        key = file.replace(".glb", "-astra_fit.glb")
        if sha256((source / file).read_bytes()).hexdigest() != pins[key]:
            raise ValueError("Changed source " + file)
    if (target / model).read_bytes() != (source / model).read_bytes():
        raise ValueError("Unexpected Amemori GLB")
    script = (source / "studio.js").read_text(encoding="utf8").replace(source.name, name)
    # The collar study hid hair and equipment during rendering.
    for key, value, count in [
        ("toggle.textContent='\u9084\u539f\u906e\u64cb\u7269';", "toggle.textContent='\u96b1\u85cf\u906e\u64cb\u7269';", 1),
        ("let isolate=true;", "let isolate=false;", 1),
        ("asset.outfit.set('pack','off');", "asset.outfit.set('pack','original');", 2),
    ]:
        if script.count(key) != count:
            raise ValueError(key)
        script = script.replace(key, value)
    key = "   unloaded77.add(asset.outfit); applyVisibility();"
    if script.count(key) != 1:
        raise ValueError(key)
    script = script.replace(key, """   unloaded77.add(asset.outfit);
   if(meta.rainProfile==='amemori_sumiha'){
    for(const slot of asset.outfit.keys())asset.outfit.set(slot,asset.defaultOutfit.get(slot)??'original');
    selectLayer('dressed');
   }
   applyVisibility();""")
    module = Path(__file__).with_suffix(".js").read_text(encoding="utf8")
    module += Path(__file__).with_name("reach84.js").read_text(encoding="utf8")
    for key, prefix in [
        ("  geo.kneeSource=source;", "  if(asset.model.userData.rainProfile==='amemori_sumiha')softenWeights(geo);"),
        ("  if(v.clip?.name==='chr_run'", "  if(role==='amemori_sumiha' && v.knees){v.clone.updateMatrixWorld(true);clearFace(v,save);separateReach(v,save)}"),
        (" function preserveKnees(view){", module),
    ]:
        if script.count(key) != 1:
            raise ValueError(key)
        script = script.replace(key, prefix + "\n" + key)
    key = "if(meta?.singleSurface)preserveKnees(view);"
    if script.count(key) != 1:
        raise ValueError(key)
    return script.replace(key, key + " if(meta?.rainProfile==='amemori_sumiha' && view.knees)shapeBends(view);")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()
    expected = build()
    player = target / "studio.js"
    if args.build:
        player.write_text(expected, encoding="utf8", newline="\n")
    if player.read_text(encoding="utf8") != expected:
        raise ValueError("Player differs from source")
    print(sha256(player.read_bytes()).hexdigest())
