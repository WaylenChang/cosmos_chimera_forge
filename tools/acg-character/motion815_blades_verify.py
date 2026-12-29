"""Reopen an 815 room on disk. Check the GLB against 814D and the authored entry routes."""

import argparse
import json
import os
import re
import struct
from collections import Counter
from copy import deepcopy
from hashlib import sha256

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["ROOM814"] = "814d"

import numpy as np
import motion814_stage as control
from motion528_pack import refs
from motion807_stage import catalog
from motion814_stage import m, digest, read, write

HOME = control.HOME.with_name("motion815")
EPS = 2e-6
ACTION = re.compile(r"(?:^|_)(jump|roll|run|dash|idle|crouch|sneak|stealth)(?:_|$)")


def unique(items):
    d = dict(items)
    if len(d) != len(items):
        raise ValueError("Duplicate key in the route or animation table")
    return d


def resources(raw, d):
    # Accessors and views may be renumbered during pruning. Replace only
    # their numeric references, preserving exact bounds, metadata and bytes.
    result = deepcopy(
        {
            k: v
            for k, v in d.items()
            if k not in ("buffers", "animations", "accessors", "bufferViews")
        }
    )
    result["animations"] = []
    buf = memoryview(raw)[28 + struct.unpack_from("<I", raw, 12)[0] :]
    assert d["buffers"] == [{"byteLength": len(buf)}]

    def resolve(index):
        view = dict(d["bufferViews"][index])
        start = view.pop("byteOffset", 0)
        end = start + view["byteLength"]
        assert 0 <= start < end <= len(buf) and view["buffer"] == 0
        return view, sha256(buf[start:end]).hexdigest()

    for table, key in refs(result):
        a = dict(d["accessors"][table[key]])
        a["bufferView"] = resolve(a["bufferView"])
        table[key] = a
    for im in result.get("images", []):
        im["bufferView"] = resolve(im["bufferView"])
    return result


def compare_unchanged(k, src, dst, base, trial):
    _, d0, a0 = base
    _, d, a = trial
    assert {s: v for s, v in src.items() if s != "samplers"} == {
        s: v for s, v in dst.items() if s != "samplers"
    }, k
    for left, right in zip(src["samplers"], dst["samplers"], strict=True):
        for field in ("input", "output"):
            i, j = left[field], right[field]
            assert {
                s: v
                for s, v in d0["accessors"][i].items()
                if s not in ("bufferView", "byteOffset")
            } == {
                s: v
                for s, v in d["accessors"][j].items()
                if s not in ("bufferView", "byteOffset")
            }, (k, field, "metadata")
            assert a0(i).tobytes() == a(j).tobytes(), (k, field, "payload")
        assert {s: v for s, v in left.items() if s not in ("input", "output")} == {
            s: v for s, v in right.items() if s not in ("input", "output")
        }, (k, "sampler")


def channels(clip, d, get, targets):
    # Use the resolved node and channel type, independent of sampler order.
    table = unique(
        [
            ((c["target"]["node"], c["target"]["path"]), clip["samplers"][c["sampler"]])
            for c in clip["channels"]
        ]
    )
    assert set(table) == set(targets), (
        clip["name"],
        "unexpected channel set",
        set(table) ^ set(targets),
    )
    values = []
    sample_time = None
    for node, path in targets:
        s = table[(node, path)]
        assert s.get("interpolation", "LINEAR") == "LINEAR", clip["name"]
        t = get(s["input"]).ravel()
        if sample_time is None:
            hz = round((len(t) - 1) / float(t[-1]))
            assert (
                hz > 0
                and hz % 30 == 0
                and np.array_equal(t, (np.arange(len(t)) / hz).astype("<f4"))
            ), (clip["name"], "clock", hz)
            sample_time = t
        else:
            assert np.array_equal(t, sample_time), (clip["name"], "mixed time channels")
        x = get(s["output"])
        expected = 3 if path == "translation" else 4
        assert x.shape == (len(t), expected) and np.isfinite(x).all(), (
            clip["name"],
            node,
            path,
            x.shape,
        )
        values.append(x)
    hip = values[0].astype(float)
    rotations = np.stack(values[1:], axis=1).astype(float)
    assert np.max(abs((rotations**2).sum(2) - 1)) < 1e-4, (
        clip["name"],
        "quaternion length",
    )
    return hz // 30, hip, rotations


def sample(data, clock):
    # Evaluate glTF LINEAR in seconds. Quaternion interpolation follows
    # the shorter arc and one sign is chosen for all four components.
    step, p, q = data
    u = clock * step
    assert u.min() >= 0 and u.max() <= len(q) - 1 + 1e-8, (
        "prefix extends beyond entry clip"
    )
    index = np.rint(u).astype(int)
    if np.max(abs(u - index)) < 1e-8:
        return p[index], q[index]
    i = np.minimum(np.floor(u).astype(int), len(q) - 2)
    w = (u - i)[:, None]
    a, b = q[i], q[i + 1]
    dot = (a * b).sum(2, keepdims=True)
    b = np.where(dot < 0, -b, b)
    theta = np.arccos(np.clip(abs(dot), 0, 1))
    f = w[:, :, None]
    weights = np.sinc(theta / np.pi)
    q0 = a * (1 - f) * np.sinc((1 - f) * theta / np.pi)
    q1 = b * f * np.sinc(f * theta / np.pi)
    return p[i] + w * (p[i + 1] - p[i]), (q0 + q1) / weights


def prefix(key, attack, source, tick, offset, moving):
    step, hip, _ = attack
    duration = (len(hip) - 1) / step
    assert type(tick) is int and 0 <= tick < duration, (key, "tick", tick, duration)
    assert type(offset) is int and offset >= 0, (key, "offset", offset)
    if moving:
        assert 3 * tick <= duration <= 4 * tick, (
            key,
            tick,
            duration,
            "prefix fraction",
        )
    # Compare the union of both native key grids, including the cut key.
    clock = np.union1d(
        np.arange(tick * step + 1) / step, np.arange(tick * source[0] + 1) / source[0]
    )
    h, q = sample(attack, clock)
    p, v = sample(source, clock + offset)
    h_err = float(abs(h - p).max())
    err = np.minimum(abs(q - v).max(2), abs(q + v).max(2))
    q_err = float(err.max())
    if max(h_err, q_err) > EPS:
        at, bone = np.unravel_index(err.argmax(), err.shape)
        raise ValueError(
            f"{key} hip {h_err} at tick {clock[abs(h - p).max(1).argmax()]}, quaternion {q_err} at tick {clock[at]} bone {bone}"
        )
    return dict(
        keys=len(clock),
        duration=duration,
        ratio=tick / duration,
        hip=h_err,
        quaternion=q_err,
    )


def category(key, row):
    found = ACTION.search(key)
    if not found:
        found = ACTION.search(row.get("mode") or "")
    mode = found.group(1) if found else "other"
    return "run" if mode == "dash" else mode


def check(tag):
    assert re.fullmatch(r"815[a-z]?", tag)
    stage = control.STAGE.with_name("motion" + tag)
    out = HOME / tag
    for root, meta in [(control.STAGE, control.META), (stage, stage / "815.json")]:
        pins = read(meta)["inputs"]
        for f in (m.MODEL, "studio.js"):
            assert digest(root / f) == pins[f], f
    assert read(control.META)["inputs"][m.MODEL].startswith("4651bef781da")
    before = catalog((control.STAGE / "studio.js").read_text("utf8"), "combat794")[2]
    menu = catalog((stage / "studio.js").read_text("utf8"), "combat794")[2]
    stems = {v["stem"] for v in before.values()}
    assert len(stems) == 40 and {v["stem"] for v in menu.values()} == stems
    assert all(menu[k]["stem"] == r["stem"] for k, r in before.items())
    base = m.read(control.STAGE / m.MODEL)
    trial = m.read(stage / m.MODEL)
    raw, d, get = trial
    assert resources(raw, d) == resources(base[0], base[1]), (
        "mesh, skin, material, scene or image changed"
    )
    old = unique([(c["name"], c) for c in base[1]["animations"]])
    clips = unique([(c["name"], c) for c in d["animations"]])
    assert len(old) == 911 and set(old) <= set(clips)
    assert set(menu) <= set(clips), sorted(set(menu) - set(clips))
    routes = (
        {}
        if tag == "815p"
        else json.loads(
            (out / "routes.json").read_text("utf8"), object_pairs_hook=unique
        )
    )
    replaced = set()
    if tag in ("815d", "815e", "815f"):
        # Left mobile rolls now share a shoulder correction with their strikes.
        from motion810_grips import pose

        replaced = {
            k
            for k, v in before.items()
            if v["family"] == "mobile" and k == "chr_adv_" + v["stem"] + "_roll"
        }
        assert len(replaced) == 27
        for key in replaced:
            src = pose(base[1], base[2], old[key])
            dst = pose(d, get, clips[key])
            for bone in ("hip", "Hips", "Root", "LeftFoot", "RightFoot"):
                # The bow original may use a 30 Hz time grid.
                stride = (len(dst["time"]) - 1) // (len(src["time"]) - 1)
                assert stride in (1, 4)
                np.testing.assert_allclose(
                    dst[bone][::stride], src[bone], atol=1e-6, err_msg=key
                )
    originals = set(old) - set(routes) - replaced
    for k in originals:
        compare_unchanged(k, old[k], clips[k], base, trial)
    targets = [
        (c["target"]["node"], c["target"]["path"])
        for c in old["chr_adv_dual_idle"]["channels"]
    ]
    assert (
        len(targets) == 54
        and targets[0][1] == "translation"
        and d["nodes"][targets[0][0]]["name"] == "Hips"
    )
    assert all(path == "rotation" for node, path in targets[1:])
    stats = {}
    coverage = Counter()
    for k, r in routes.items():
        src = r["from"]
        assert k.startswith("chr_atk_") and k in clips and src in clips and src != k, (
            k,
            src,
        )
        a = channels(clips[k], d, get, targets)
        b = channels(clips[src], d, get, targets)
        mode = category(src, menu.get(src, {}))
        moving = mode in {"jump", "roll", "run"}
        rec = prefix(k, a, b, r["tick"], r["offset"], moving)
        stem = menu.get(src, {}).get("stem") or menu.get(k, {}).get("stem")
        assert stem in stems, (k, src, stem)
        assert menu.get(k, {}).get("stem", stem) == stem, (k, src, "stem")
        stats[k] = dict(rec, stem=stem, mode=mode)
        coverage[mode] += 1
    if tag != "815p":
        assert {v["stem"] for v in stats.values()} == stems, "missing weapon routes"
    for k in set(clips) - set(old) - set(routes):
        channels(clips[k], d, get, targets)
    result = dict(
        player=digest(stage / "studio.js"),
        model=digest(stage / m.MODEL),
        tag=tag,
        assets=True,
        clips=len(clips),
        unchanged=len(originals),
        changed=len(old) - len(originals),
        added=len(clips) - len(old),
        stems=len(stems),
        routes=len(stats),
        coverage=dict(coverage),
        keys=sum(v["keys"] for v in stats.values()),
        max_hip_m=max((v["hip"] for v in stats.values()), default=0),
        max_quaternion_error=max((v["quaternion"] for v in stats.values()), default=0),
    )
    write(out / "blades-verify.json", dict(result, details=stats))
    print(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("tag", nargs="?", default="815")
    check(parser.parse_args().tag)
