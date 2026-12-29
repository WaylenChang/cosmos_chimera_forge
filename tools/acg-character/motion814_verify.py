"""Reopen the served room, channels, original assets and signed worker inputs."""

from collections import Counter
from copy import deepcopy
import base64
import re
import numpy as np
from motion814_stage import (
    verify,
    src,
    STAGE,
    OUT,
    HOME,
    TAG,
    m,
    read,
    write,
    digest,
)
from motion814_kernel import GRID
from motion814_perf import stamps
from motion807_stage import catalog, group
from motion794_stage import edit_track


def check():
    verify()
    before = (src.STAGE / "studio.js").read_text("utf8")
    player = (STAGE / "studio.js").read_text("utf8")
    old, new = [base64.b64encode(k.read_bytes()).decode() for k in (src.GRID, GRID)]
    assert player.count(new) == before.count(old) == 3

    def modules(js):
        return Counter(re.findall(r"AGFzbQ[0-9a-zA-Z+/=]{120,}", js))

    assert modules(before) == modules(player.replace(new, old))

    def clock(js):
        i = js.index("function clock96()")
        return js[i : js.index(" const original=draw,sim=clock96()", i)]

    assert clock(before) == clock(player)
    assert (
        catalog(player.replace(new, old), "workerSource415")[2]
        == catalog(stamps(before), "workerSource415")[2]
    )
    for key, h in (read(src.META)["inputs"] | read(src.META)["generated"]).items():
        if key not in (m.MODEL, "studio.js", "verify.cjs", "room.js"):
            assert digest(STAGE / key) == h
    raw, d, get = m.read(STAGE / m.MODEL)
    raw0, d0, get0 = m.read(src.STAGE / m.MODEL)
    # Pruning renumbers accessors interleaved with the legacy attack channels.
    # Resolve the numeric IDs to their metadata and exact binary payloads.
    from motion528_pack import refs, read_parts
    from hashlib import sha256

    def resources(raw):
        doc, buf = read_parts(raw)
        doc["animations"] = []

        def resolve(i):
            view = dict(doc["bufferViews"][i])
            start = view.pop("byteOffset", 0)
            return (view, sha256(buf[start : start + view["byteLength"]]).hexdigest())

        for table, k in refs(doc):
            ac = dict(doc["accessors"][table[k]])
            ac["bufferView"] = resolve(ac["bufferView"])
            table[k] = ac
        for im in doc.get("images", []):
            im["bufferView"] = resolve(im["bufferView"])
        return {
            k: v
            for k, v in doc.items()
            if k not in ["buffers", "bufferViews", "accessors"]
        }

    assert resources(raw) == resources(raw0)
    clips = {c["name"]: c for c in d["animations"]}
    base = {c["name"]: c for c in d0["animations"]}
    added = read(OUT / "added.json")
    edits = {r["clip"]: r for r in read(OUT / "trial.json")}
    assert len(clips) == len(d["animations"]) == len(base) + len(added)
    assert list(clips) == list(base) + added
    menu = catalog(player, "combat794")[2]
    assert all(menu[k] == v for k, v in catalog(before, "combat794")[2].items())
    gear = catalog(player, "data805")[2]["clips"]
    changed_keys = 0
    for k, c in clips.items():
        r = edits.get(k)
        template = k if k in base else r["template"]
        c0 = base[template]
        assert c0["channels"] == c["channels"], k
        if k in added:
            assert (
                menu[k]["stem"] == menu[template]["stem"] and gear[k] == gear[template]
            )
        ext = c0.get("extras", {})
        assert c.get("extras", {}) == (dict(ext, study=TAG) if r else ext), k
        if r and r.get("file"):
            p = HOME / r["folder"] / r["file"]
            assert digest(p) == r["source"], k
            with np.load(p) as ref:
                data = dict(ref)
            changed_keys += len(data["time"])
        else:
            data = None
        for sam, orig in zip(c["samplers"], c0["samplers"], strict=True):
            assert get(sam["input"]).tobytes() == get0(orig["input"]).tobytes(), k
            assert sam.get("interpolation", "LINEAR") == orig.get(
                "interpolation", "LINEAR"
            )
            val = get(sam["output"])
            if not r:
                assert val.tobytes() == get0(orig["output"]).tobytes(), k
            else:
                assert np.isfinite(val).all()
        if data:
            for channel in c["channels"]:
                t = channel["target"]
                name = d["nodes"][t["node"]]["name"]
                i = channel["sampler"]
                val = get(c["samplers"][i]["output"])
                if t["path"] == "translation" and name == "Hips":
                    name = "hip"
                elif t["path"] != "rotation":
                    name = None
                if r.get("preserve_channels") and (name not in data or name == "hip"):
                    assert val.tobytes() == get0(c0["samplers"][i]["output"]).tobytes()
                    continue
                expected = data[name]
                err = np.abs(val - expected)
                if name != "hip":
                    err = np.minimum(err, np.abs(val + expected))
                assert err.max() < 1e-6, (k, name, err.max())
    for camera in {r["camera"] for r in edits.values()} - {0}:
        oldset = group(before, camera)[2]
        newset = group(player, camera)[2]
        assert oldset.get("parts") == newset.get("parts")
        for k, t in newset["tracks"].items():
            if k not in edits:
                assert oldset["tracks"][k] == t, k
                continue
            r = edits[k]
            if r.get("file"):
                with np.load(HOME / r["folder"] / r["file"]) as ref:
                    target = deepcopy(
                        oldset["tracks"][k if k in base else r["template"]]
                    )
                    assert t == edit_track(r, target, dict(ref), before), k
    result = dict(
        player=digest(STAGE / "studio.js"),
        model=digest(STAGE / m.MODEL),
        clips=len(clips),
        changed=len(edits) - len(added),
        added=len(added),
        unchanged=len(clips) - len(edits),
        keys=changed_keys,
        grid=digest(GRID),
    )
    write(OUT / "verified.json", result)
    print(result)


if __name__ == "__main__":
    check()
