"""Apply only the approved task-specific deltas to the immutable 812F model and tracks."""

from collections import defaultdict
import struct
from motion807_stage import (
    group,
    compress,
    m,
    np,
    digest,
    prune,
    write,
    read,
    dumps,
    once,
)
from motion794_stage import channel_data, edit_track
from motion813_stage import parent


def assemble(js, ui, dest, home, out, tag):
    raw, d, get = m.read(parent.STAGE / m.MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    start = len(d["accessors"]), len(d["bufferViews"]), len(binary)
    clips = {c["name"]: c for c in d["animations"]}
    before = {r["clip"]: r for r in read(parent.OUT / "trial.json")}
    groups = defaultdict(list)
    changed = {}
    for name, count in (("banner", 1), ("wheel", 4), ("hammer", 1), ("sword", 4)):
        rows = read(home / name / "trial.json")
        assert len(rows) == count
        for r in rows:
            k = r["clip"]
            assert r["folder"] == name and k not in changed
            old = before[k]
            for key in [
                "events",
                "event",
                "template",
                "family",
                "held",
                "frames",
                "camera",
            ]:
                assert r[key] == old[key], (k, key)
            changed[k] = r
            groups[r["camera"]].append(r)
    for camera, rows in groups.items():
        i, j, g = group(js, camera)
        for r in rows:
            k = r["clip"]
            path = home / r["folder"] / r["file"]
            assert digest(path) == r["source"]
            with np.load(path) as src:
                q = dict(src)
            clip = clips[k]
            ext = clip.get("extras", {})
            assert ext.get("events30", []) == r["events"]
            assert np.array_equal(
                q["time"].astype("<f4"), get(clip["samplers"][0]["input"]).ravel()
            )
            channel_data(q, d, binary, clip, r)
            clip["extras"] = dict(ext, study=tag)
            t = g["tracks"][k]
            g["tracks"][k] = edit_track(r, t, q, js)
        js = js[:i] + dumps(g) + js[j:]
    compress(d, binary, *start, [clips[k] for k in changed])
    dest.write_bytes(prune(m.encode(d, binary), out / "prune.json", count=len(clips)))
    write(out / "trial.json", list(changed.values()))
    ui = once(
        ui,
        " const presets={",
        """ const presets={
  '大劍架勢與撥擋':'adv_sword_2h_idle def_sword_2h_guard def_sword_2h_block def_sword_2h_parry adv_sword_2h_idle',
  '軍旗衝刺':'adv_banner_2h_idle adv_banner_2h_run atk_banner_2h_dash adv_banner_2h_idle',
  '雙持輪斬落地':'adv_dual_idle atk_dual_flurry adv_dual_idle',
  '重錘側翻':'adv_axe_hammer_2h_idle adv_axe_hammer_2h_roll adv_axe_hammer_2h_idle',
  '持武煞停':'adv_sword_2h_run adv_sword_2h_idle adv_sword_2h_walk adv_sword_2h_crouch adv_sword_2h_idle',""",
    )
    return js, ui
