"""Compare 428 sword selections against a read-only snapshot of the game controller."""
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "Art/_incoming"
ROOM = ART / "astraArt18/fitting/cloth428"
OUT = ART / "motion429/guard"
GUARD = "chr_atk_sword_shield_guard_front"
SLASH = "chr_atk_sword_1h_front"
COMMAND = "chr_command_attack"
REQUESTS = {"BlockAttack": "chr_block_attack", "Attack": "chr_atk_melee_front"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def summarize_model():
    pins = json.loads((ROOM / "428.json").read_bytes())["inputs"]
    model = (ROOM / "amemori_sumiha.glb").read_bytes()
    check(hashlib.sha256(model).hexdigest() == pins["amemori_sumiha.glb"], "Model changed")
    check(hashlib.sha256((ROOM / "studio.js").read_bytes()).hexdigest() == pins["studio.js"], "Player changed")
    magic, version, total, size, kind = struct.unpack_from("<4sIII4s", model)
    check((magic, version, total, kind) == (b"glTF", 2, len(model), b"JSON"), "Invalid GLB")
    doc = json.loads(model[20:20 + size])
    binary = memoryview(model)[28 + size:]

    def payload(index):
        data = doc["accessors"][index]
        view = doc["bufferViews"][data["bufferView"]]
        check(data["componentType"] == 5126 and not data.get("sparse"), "Unexpected accessor")
        width = {"SCALAR": 4, "VEC3": 12, "VEC4": 16}[data["type"]]
        check(view.get("byteStride", width) == width and view["buffer"] == 0, "Unexpected buffer")
        start = view.get("byteOffset", 0) + data.get("byteOffset", 0)
        length = width * data["count"]
        check(start + length <= len(binary), "Incomplete accessor")
        return binary[start:start + length]

    groups = json.loads((ROOT / "Data/character-anims/character-anims.json").read_bytes())
    spec, = [g for g in groups if g["grip_mode"] == "one_hand_shield"]
    events = {"chr_" + c["action_id"]: c["events"] for c in spec["clips"]}
    summary = {}
    tracks = {}
    for name in [GUARD, SLASH, COMMAND, *REQUESTS.values()]:
        matches = [a for a in doc["animations"] if a["name"] == name]
        if not matches:
            check(name == REQUESTS["BlockAttack"], f"Missing {name}")
            summary[name] = None
            continue
        anim, = matches
        curves = {}
        ends = set()
        for channel in anim["channels"]:
            target = channel["target"]
            sampler = anim["samplers"][channel["sampler"]]
            key = (target["node"], target["path"])
            check(key not in curves, f"Duplicate {key}")
            times = payload(sampler["input"])
            ends.add(round(struct.unpack_from("<f", times, len(times) - 4)[0], 6))
            curves[key] = (sampler.get("interpolation", "LINEAR"), hashlib.sha256(times).hexdigest(),
                           hashlib.sha256(payload(sampler["output"])).hexdigest())
        tracks[name] = curves
        summary[name] = {"channels": len(curves), "end_seconds": sorted(ends), "contract_events": events[name]}
    check(tracks[GUARD].keys() == tracks[SLASH].keys(), "Mismatched sword channel sets")
    diff = [key for key in tracks[GUARD] if tracks[GUARD][key] != tracks[SLASH][key]]
    return {"model": pins["amemori_sumiha.glb"], "player": pins["studio.js"], "clips": summary,
            "guard_vs_slash_changed_channel_count": len(diff),
            "changed_nodes": sorted({doc["nodes"][i]["name"] for i, _ in diff})}


def check_snapshot():
    game = json.loads((OUT / "game.json").read_bytes())
    check(not game["role_tree_truncated"], "Incomplete role tree")
    files = dict(game["role_assets"])
    states = game["states"]
    check("Anim/chr_command_attack.fbx" in files, "Missing command FBX")
    links = {(states[n]["guid"], states[n]["file_id"]) for n in [*REQUESTS, "CommandAttack"]}
    check(len(links) == 1 and next(iter(links))[0] == game["command_fbx_guid"], "Recheck controller mappings")
    for name in [*REQUESTS.values(), GUARD, SLASH]:
        check(f"Anim/{name}.fbx" not in files, f"Review optional FBX {name}")
    return {"game_commit": game["commit"], "controller_alias_reproduced": True,
            "requested_by_builder": REQUESTS, "serialized_clip": COMMAND, "unity_playback": "unobserved"}


if __name__ == "__main__":
    result = {**check_snapshot(), **summarize_model()}
    (OUT / "comparison.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))
