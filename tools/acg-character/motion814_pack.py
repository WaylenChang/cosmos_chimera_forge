"""Disjoint native-key replacements plus planted alert and guard variants."""

from collections import defaultdict
from copy import deepcopy
import struct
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
    once,
)
from motion810_grips import channel_data, pose
from motion794_stage import edit_track
from motion814_stage import src
from motion814_idle import watch


def inputs(home, tag):
    rows = {}
    for owner in ("heavy", "dual", "shield"):
        files = ["trial", "added"] if owner == "shield" else ["trial"]
        if owner == "shield" and tag != "814":
            files.append("base")
        for name in files:
            for row in read(home / owner / (name + ".json")):
                k = row["clip"]
                assert row["folder"] == owner and k not in rows, k
                rows[k] = (row, name == "added")
    return rows


def export(q, d, binary, clip, r, tag):
    ext = dict(clip.get("extras", {}))
    assert ext.get("events30", []) == r["events"], (r["clip"], ext, r)
    if r.get("preserve_channels"):
        from motion814_dual import legacy

        legacy(q, d, binary, clip, r)
    else:
        # Always retain the exact original sample clock, including 240 Hz keys.
        channel_data(q, d, binary, clip, dict(r, grip_parent="809c"))
    clip["extras"] = dict(ext, study=tag)


def assemble(js, ui, dest, home, out, tag):
    import motion814_dual
    import motion814_shield
    from motion814_mix import transition

    raw, d, a = m.read(src.STAGE / m.MODEL)
    b = profile(d, a)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    start = len(d["accessors"]), len(d["bufferViews"]), len(binary)
    clips = {c["name"]: c for c in d["animations"]}
    menu = catalog(js, "combat794")[2]
    kits = catalog(js, "data805")[2]
    changes = inputs(home, tag)
    if tag == "814d":
        recovery = read(home / "recovery" / "trial.json")
        assert len(recovery) == 6
        for row in recovery:
            k = row["clip"]
            old, extra = changes[k]
            assert not extra and old["events"] == row["events"] == [46]
            assert row["folder"] == "recovery" and old["folder"] == "heavy"
            changes[k] = row, False
    groups = defaultdict(list)
    for key, (r, extra) in changes.items():
        assert (key not in clips) == extra, key
        groups[r["camera"]].append(key)
    idle = {
        r["clip"]: r for r in read(src.parent.OUT / "added.json") if r["mode"] == "idle"
    }
    for k, r in idle.items():
        if k not in changes:
            groups[r["camera"]].append(k)
    added = []
    writes = []
    receipt = []

    def add(key, base, fields):
        assert key not in clips and key not in menu
        c = clips[key] = deepcopy(clips[base])
        c["name"] = key
        d["animations"].append(c)
        menu[key] = {**menu[base], **fields}
        kits["clips"][key] = kits["clips"][base]
        added.append(key)
        return c

    for camera, keys in groups.items():
        if camera:
            i, j, g = group(js, camera)
        for key in keys:
            if key in changes:
                r, extra = changes[key]
                base = r["template"] if extra else key
                if extra:
                    c = add(
                        key, base, {x: r[x] for x in ["label", "baseClip", "variant"]}
                    )
                else:
                    c = clips[key]
                path = home / r["folder"] / r["file"]
                assert digest(path) == r["source"], key
                with np.load(path) as stored:
                    q = dict(stored)
                export(q, d, binary, c, r, tag)
                writes.append(c)
                receipt.append(r)
                if camera:
                    t = deepcopy(g["tracks"][base])
                    g["tracks"][key] = edit_track(r, t, q, js)
                    if extra:
                        g["labels"][key] = r["label"]
            else:
                q = pose(d, a, clips[key])
            if key not in idle:
                continue
            orig = idle[key]
            new = key.replace("_idle", "_watch")
            fields = {"label": orig["label"].split("・")[0] + "・警戒待機"}
            if "baseClip" in menu[key]:
                fields["baseClip"] = menu[key]["baseClip"].replace("_idle", "_watch")
            c = add(new, key, fields)
            row = dict(
                orig, clip=new, template=key, source_frames=orig["frames"], **fields
            )
            q2, t2 = watch(q, g["tracks"][key], row, b, js)
            export(q2, d, binary, c, row, tag)
            g["tracks"][new] = t2
            g["labels"][new] = row["label"]
            writes.append(c)
            receipt.append(row)
        if camera:
            js = js[:i] + dumps(g) + js[j:]
    for name, data in [("combat794", menu), ("data805", kits)]:
        i, j, _ = catalog(js, name)
        js = js[:i] + dumps(data) + js[j:]
    assert len(added) == 54 and len(idle) == 42 and len(writes) == len(changes) + 42
    compress(d, binary, *start, writes)
    dest.write_bytes(prune(m.encode(d, binary), out / "prune.json", count=len(clips)))
    write(out / "trial.json", receipt)
    write(out / "added.json", added)
    print(
        "Exported",
        len(clips),
        "edited",
        len(writes) - len(added),
        "added",
        len(added),
        flush=True,
    )
    js = motion814_shield.patch(motion814_dual.patch(js, clearance=tag != "814"))
    ui = once(
        ui,
        " const presets={",
        """ const presets={
  '重錘負重起步':'adv_axe_hammer_2h_watch adv_axe_hammer_2h_walk adv_axe_hammer_2h_run adv_axe_hammer_2h_watch',
  '大劍警戒與閃避':'adv_sword_2h_watch adv_sword_2h_jump adv_sword_2h_idle adv_sword_2h_roll adv_sword_2h_watch adv_sword_2h_crouch adv_sword_2h_idle',
  '單手劍架擋':'adv_sword_1h_watch def_sword_1h_guard def_sword_1h_block def_sword_1h_parry adv_sword_1h_idle',
  '雙持警戒與架擋':'adv_dual_watch def_dual_guard def_dual_block def_dual_parry adv_dual_idle',""",
    )
    if tag != "814":
        # The dragged tip leaves the full-body window on the planted take.
        # Follow both blend weights and preserve orbit and close-up framing.
        js = once(
            js,
            "   scale+=s*(dash?.86:wheel?.72:guard?.42:jump?.41:roll?.34:0);",
            """   const carry=a.stem==='sword_2h'&&a.adventure;
   scale+=s*(dash?.86:wheel?.72:guard?.42:jump?.41:roll?.34:carry?.23:0);""",
        )
    return transition(js), ui
