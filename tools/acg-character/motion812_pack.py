"""Assemble disjoint weapon edits and additional planted poses. Reject stale inputs."""

import copy
import struct
from collections import defaultdict
from motion807_stage import (
    catalog,
    group,
    compress,
    m,
    np,
    digest,
    prune,
    write,
    read,
    dumps,
    profile,
)
from motion810_grips import channel_data, edit_track, pose
from motion794_stage import edit_track as normal
from motion812_stance import make, row
from motion812_mix import controls, mixer
from motion812_ranged import mount
from motion811_stage import STAGE


def assemble(js, ui, dest, home, out, tag):
    raw, d, a = m.read(STAGE / m.MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    start = len(d["accessors"]), len(d["bufferViews"]), len(binary)
    b = profile(d, a)
    clips = {c["name"]: c for c in d["animations"]}
    menu = catalog(js, "combat794")[2]
    types = catalog(js, "types803")[2]
    kits = catalog(js, "data805")[2]
    edits = {}
    groups = defaultdict(list)
    inputs = {
        "heavy/final": "trial.json",
        "blades": "trial.json",
        "ranged": "trialB.json",
    }
    if tag != "812":
        inputs = {
            "heavy/third": "trial.json",
            "blades": "trial.json",
            "ranged": "trialC.json",
            "bare": "trial.json",
        }
    for family, manifest in inputs.items():
        for r in read(home / family / manifest):
            k = r["clip"]
            assert (
                k in clips
                and k not in edits
                and r["folder"]
                in (
                    {"heavy/revision", "heavy/second", family}
                    if family.startswith("heavy/")
                    else {family}
                )
            ), (k, family)
            edits[k] = r
            groups[r["camera"]].append(k)
    for k, item in menu.items():
        if (
            k.startswith("chr_adv_")
            and item.get("mode") == "walk"
            and item["family"] != "unarmed"
            and k not in edits
        ):
            groups[item["camera"]].append(k)
    added = []
    for camera, batch in groups.items():
        if camera:
            i, j, g = group(js, camera)
        for k in batch:
            c = clips[k]
            if k in edits:
                r = edits[k]
                p = home / r["folder"] / r["file"]
                assert digest(p) == r["source"], k
                q = dict(np.load(p))
                ext = dict(c.get("extras", {}))
                assert ext.get("events30", []) == r["events"], (k, ext, r["events"])
                oldtime = a(c["samplers"][0]["input"]).ravel()
                assert np.allclose(oldtime, q["time"], atol=1e-6), k
                channel_data(
                    q,
                    d,
                    binary,
                    c,
                    dict(r, grip_parent="809c") if r.get("native812") else r,
                )
                c["extras"] = dict(ext, study=tag)
                if not camera:
                    assert r["family"] == "unarmed"
                    continue
                t = g["tracks"][k]
                if r["family"] == "mobile":
                    g["tracks"][k] = mount(t, q, r)
                else:
                    g["tracks"][k] = (normal if r.get("native_240") else edit_track)(
                        r, t, q, js
                    )
            else:
                q = pose(d, a, c)
            if not (k.startswith("chr_adv_") and menu[k].get("mode") == "walk"):
                continue
            for mode in ["idle", "crouch"]:
                t = copy.deepcopy(g["tracks"][k])
                r, item = row(k, menu[k], t, mode, types, q)
                key = r["clip"]
                assert key not in clips
                fresh, track = make(q, t, r, b, g, js)
                clip = copy.deepcopy(c)
                clip["name"] = key
                channel_data(fresh, d, binary, clip, r)
                clip["extras"].update(study=tag, locomotion=mode, adventure=True)
                clips[key] = clip
                d["animations"].append(clip)
                g["tracks"][key] = track
                g["labels"][key] = r["label"]
                menu[key] = item
                kits["clips"][key] = kits["clips"][k]
                added.append(r)
        print(camera, len(batch), len(added), flush=True)
        if camera:
            js = js[:i] + dumps(g) + js[j:]
    for marker, new in [("combat794", menu), ("data805", kits)]:
        i, j, _ = catalog(js, marker)
        js = js[:i] + dumps(new) + js[j:]
    assert len({r["stem"] for r in added}) == 39 and len(added) == 84
    changed = list(edits) + [r["clip"] for r in added]
    compress(d, binary, *start, [clips[k] for k in changed])
    dest.write_bytes(prune(m.encode(d, binary), out / "prune.json", count=len(clips)))
    write(out / "trial.json", list(edits.values()))
    write(out / "added.json", added)
    write(out / "menu.json", dict(types=types, actions=menu))
    write(
        out / "plan.json",
        dict(revised=list(edits), added=changed[len(edits) :], total=len(clips)),
    )
    return mixer(js), controls(ui)
