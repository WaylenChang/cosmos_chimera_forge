"""Build connected, independently selectable takes on the original 814D rig."""

from copy import deepcopy
from collections import defaultdict
import struct, re
from motion815_stage import src, HOME, OUT, TAG, m, read, write, digest
from motion807_stage import compress, profile, catalog, group, dumps, prune
from motion794_stage import channel_data
from motion810_grips import pose, tool
from motion815_travel import (
    np,
    phase,
    quat,
    sample,
    mix,
    ease,
    fit,
    original,
    directional_jump,
    right_roll,
    forward,
    backward,
    moving_strike,
    step_in,
    mobile,
    remount,
)


def source_rows():
    for family in ("blades", "mobile", "heavy"):
        root = HOME / family
        table = root / "trial.json"
        for r in read(table):
            assert digest(root / r["file"]) == r["source"]
            yield dict(r, folder=family)


def frames(q):
    n, rem = divmod(len(q["time"]) - 1, 4)
    assert not rem
    return n


class Study:
    def __init__(self, js):
        self.js = js
        raw, self.d, self.a = m.read(src.STAGE / m.MODEL)
        self.b = profile(self.d, self.a)
        self.binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
        self.first = (
            len(self.d["accessors"]),
            len(self.d["bufferViews"]),
            len(self.binary),
        )
        self.clips = {z["name"]: z for z in self.d["animations"]}
        self.old = dict(self.clips)
        self.patches = {}
        self.menu = self.catalog("combat794")
        self.initial = deepcopy(self.menu)
        self.types = catalog(js, "types803")[2]
        self.gear = self.catalog("data805")["clips"]
        self.groups = {}
        self.names = list(pose(self.d, self.a, self.old["chr_adv_dual_idle"]))
        self.edits = {}
        self.routes = {}
        self.strikes = defaultdict(dict)
        self.cues = {
            r["template"]: int(r["cue"].split("@")[1].split()[0])
            for r in read(HOME.parent / "motion794/mobile/trial.json")
        }
        for r in source_rows():
            self.strikes[r["stem"], r.get("variant") or ""][r["mode"]] = r
        assert len(self.strikes) == 43, (len(self.strikes), self.strikes.keys())
        self.cache = {}

    def catalog(self, key):
        i, j, x = catalog(self.js, key)
        self.patches[i] = (j, x)
        return x

    def kit(self, cam):
        if cam not in self.groups:
            i, j, g = group(self.js, cam)
            self.groups[cam] = g
            self.patches[i] = (j, g)
        return self.groups[cam]

    def read(self, key):
        if key not in self.cache:
            c = self.old[key]
            r = self.menu[key]
            q = {}
            for ch in c["channels"]:
                tar = ch["target"]
                name = self.d["nodes"][tar["node"]]["name"]
                if tar["path"] == "translation" and name == "Hips":
                    name = "hip"
                elif tar["path"] != "rotation":
                    continue
                if name not in self.names:
                    continue
                s = c["samplers"][ch["sampler"]]
                t = self.a(s["input"]).ravel()
                n = round(float(t[-1]) * 30) * 4 + 1
                v = self.a(s["output"]).astype(float)
                if len(t) != n:
                    assert n == 4 * (len(t) - 1) + 1
                    u = np.arange(len(t), dtype=float)
                    v = m.sample(u, v, 2 * len(t) - 1, name != "hip")
                    v = m.sample(np.arange(len(v), dtype=float), v, n, name != "hip")
                q[name] = v
            q["time"] = np.arange(n) / 120
            assert set(q) == set(self.names), (key, set(self.names) - set(q))
            if r["family"] == "heavy":
                tool(q, self.track(key))
            self.cache[key] = q
        return self.cache[key]

    def track(self, k):
        return self.kit(self.menu[k]["camera"])["tracks"][k]

    def put(self, k, q, r, template, events=(), track=None, route=None):
        assert k not in self.edits, k
        c = deepcopy(self.old[template])
        if len(c["channels"]) != 54:
            c = deepcopy(self.old["chr_atk_unarmed_jump"])
        c["name"] = k
        if k in self.old:
            self.d["animations"][self.d["animations"].index(self.old[k])] = c
        else:
            self.d["animations"].append(c)
        self.clips[k] = c
        self.menu[k] = r
        if r["family"] != "unarmed":
            gear = self.gear[self.idle]
            if k in self.gear:
                assert self.gear[k] == gear, (k, self.gear[k], gear)
            self.gear[k] = gear
        raw_pose = q
        if (
            TAG in ("815d", "815e", "815f")
            and r.get("mode") == "roll"
            and r.get("direction") in ("left", "right")
        ):
            # Retain the same base take for the corresponding strike.
            # Correct once, before writing either the body or prop.
            from motion815_heavy_roll import correct as long_weapon
            from motion815_mobile_roll import correct as ranged
            from motion815_blades_roll import correct as blade

            correct = {"heavy": long_weapon, "mobile": ranged}.get(r["family"], blade)
            q = correct({k: v.copy() for k, v in q.items()}, r["stem"], self.b)
        n = frames(q)
        row = dict(
            r,
            clip=k,
            template=template,
            frames=n,
            events=list(events),
            event=events[0] if events else 0,
        )
        channel_data(q, self.d, self.binary, c, row)
        attrs = dict(
            study=TAG, locomotion=r.get("mode"), adventure=r.get("adventure", False)
        )
        if r.get("mode") == "roll":
            attrs["rollDirection"] = r["direction"]
        c["extras"] = {**self.old.get(k, {}).get("extras", {}), **c["extras"], **attrs}
        if route:
            src_key, cut, offset = route
            assert k.startswith("chr_atk_") and cut + offset <= frames(
                self.cache[src_key]
            )
            self.routes[k] = {"from": src_key, "tick": cut, "offset": offset}
        if r["camera"]:
            g = self.kit(r["camera"])
            if track is None:
                if r["family"] == "mobile":
                    track = mobile.mount(self.track(self.idle), r, q, self.b)
                else:
                    track = deepcopy(g["tracks"][template])
            if r["family"] == "heavy":
                rate = (len(g["tracks"][template]["pose"]) - 1) // round(
                    self.a(self.old[template]["samplers"][0]["input"])[-1].item() * 30
                )
                assert rate in (4, 8), (k, rate)
                pos = m.sample(q["time"], q["origin"], rate * n + 1)
                aq = m.sample(q["time"], quat(q["rotation"]), rate * n + 1, True)
                track["pose"] = np.c_[pos, m.continuous(aq)].tolist()
            g["tracks"][k] = track
            g["labels"][k] = r["label"]
        self.edits[k] = row
        if k.startswith("chr_adv_"):
            self.cache[k] = raw_pose

    def meta(self, mode, label, adv, **info):
        r = dict(
            stem=self.stem,
            family=self.family,
            camera=self.cam,
            label=self.title + "・" + label,
            mode=mode,
            adventure=adv,
            **info,
        )
        if self.suffix:
            r.update(
                variant="short",
                baseClip=("chr_adv_" if adv else "chr_atk_")
                + self.stem
                + "_"
                + self.part,
            )
        return r

    def add(self, part, q, mode, label, adv=True, events=(), route=None, **info):
        self.part = part
        r = self.meta(mode, label, adv, **info)
        k = ("chr_adv_" if adv else "chr_atk_") + self.stem + "_" + part + self.suffix
        assert k not in self.clips, k
        self.put(
            k,
            q,
            r,
            self.idle if self.stem != "unarmed" else "chr_adv_unarmed_walk",
            events,
            route=route,
        )
        return k

    def setup(self, stem, variant):
        self.cache = {}
        self.stem = stem
        self.family = self.types[stem]["family"]
        self.title = self.types[stem]["label"]
        self.suffix = "_" + variant if variant else ""
        self.prefix = "chr_adv_" + stem + "_"
        self.idle = self.prefix + "idle" + self.suffix
        self.cam = 0 if stem == "unarmed" else self.menu[self.idle]["camera"]
        self.row = dict(camera=self.cam, stem=stem, family=self.family)
        self.rig = {}
        for mode, r in self.strikes[stem, variant].items():
            with np.load(HOME / r["folder"] / r["file"]) as f:
                keys = self.names + (
                    ["origin", "rotation"] if self.family == "heavy" else []
                )
                self.rig[mode] = r, {x: f[x] for x in keys}
        assert len(self.rig) == 3
        if stem == "unarmed":
            # Reuse the paired traversal support and tucked arm postures,
            # closing both empty hands in their native fist shape.
            fist = self.read("chr_atk_unarmed_jump")
            for part in ("idle", "crouch", "jump", "roll"):
                ref = self.read("chr_adv_dual_" + part)
                q = sample(ref, phase(ref))
                for k in q:
                    if k.endswith(("Proximal", "Intermediate", "Distal")):
                        q[k][:] = fist[k][0]
                self.add(
                    part,
                    q,
                    part,
                    dict(idle="待機", crouch="蹲起", jump="前跳", roll="左翻滾")[part],
                    **({"direction": "left"} if part == "roll" else {}),
                )
        self.ready = self.read(self.idle)
        self.crouch = self.prefix + "crouch" + self.suffix
        self.low = self.read(self.crouch)
        self.sneak = self.add(
            "sneak",
            step_in(sample(self.low, 20 + np.arange(193) / 6), self.b),
            "sneak",
            "潛行",
        )
        self.roll = self.prefix + "roll"
        self.jump = self.prefix + "jump"
        for name in ("jump", "roll"):
            if variant:
                # The original shares one traversal across head lengths.
                q = self.read(self.prefix + name)
                self.add(
                    name,
                    q,
                    name,
                    "左翻滾" if name == "roll" else "前跳",
                    **({"direction": "left"} if name == "roll" else {}),
                )
        self.jump += self.suffix
        self.roll += self.suffix
        self.menu[self.roll].update(direction="left", label=self.title + "・左翻滾")
        self.menu[self.jump].update(direction="forward", label=self.title + "・前跳")
        self.front = "chr_atk_" + stem + "_roll" + self.suffix
        left = self.read(self.roll)
        if TAG in ("815d", "815e", "815f") and self.family == "mobile":
            self.put(self.roll, left, self.menu[self.roll], self.roll)
        if stem == "unarmed":
            front = self.read("chr_atk_dual_roll")
            q, hit, cut = moving_strike(
                front,
                self.rig["rise"][1],
                self.rig["rise"][0]["event"],
                "roll",
                self.row,
                self.b,
            )
            self.add("roll", q, "roll", "前翻攻擊", False, [hit], direction="forward")
            self.cache[self.front] = q
        roll = forward(left, self.read(self.front), self.row, self.b)
        self.forward = self.add(
            "roll_forward", roll, "roll", "前翻滾", direction="forward"
        )
        if stem == "unarmed":
            self.routes[self.front] = {"from": self.forward, "tick": 21, "offset": 0}
        self.add("roll_right", right_roll(left), "roll", "右翻滾", direction="right")
        rev = backward(roll, self.ready, self.row, self.b)
        self.add("roll_backward", rev, "roll", "後翻滾", direction="backward")
        for d, text in [("left", "左"), ("right", "右"), ("backward", "後")]:
            self.add(
                "jump_" + d,
                directional_jump(self.read(self.jump), d),
                "jump",
                text + "跳",
                direction=d,
            )

    def cuts(self):
        for mode, (r, old) in self.rig.items():
            rise = mode == "rise"
            for sneak in [False, True] if rise else [False]:
                source = self.sneak if sneak else self.crouch if rise else self.idle
                offset = 16 if sneak else 32 if rise else 0
                t = phase(old)
                w = ease(t, 4, min(r["event"] - 5, 16))
                pre = sample(self.read(source), t + offset)
                q = mix(pre, old, w)
                fit(q, self.row, self.b, mask=(w > 0) & (w < 1))
                label = (
                    ("潛行上撈" if sneak else "蹲姿上撈")
                    if rise
                    else ("左橫掃" if mode == "sweep_l" else "右橫掃")
                )
                self.add(
                    "sneak_rise" if sneak else mode,
                    q,
                    mode,
                    label,
                    False,
                    r["events"],
                    (source, 4, offset),
                )
        for move in ("roll", "jump"):
            for d, text in [("left", "左"), ("right", "右"), ("backward", "後")]:
                part = move + "_" + d
                source = (
                    self.roll
                    if part == "roll_left"
                    else self.prefix + part + self.suffix
                )
                base = self.read(source)
                kind = dict(left="sweep_l", right="sweep_r", backward="rise")[d]
                row, strike = self.rig[kind]
                q, e, cut = moving_strike(
                    base, strike, row["event"], move, self.row, self.b
                )
                label = (
                    text
                    + ("翻滾" if move == "roll" else "跳")
                    + ("上撈" if d == "backward" else "橫掃")
                )
                self.add(
                    part,
                    q,
                    move,
                    label,
                    False,
                    [e + x - row["event"] for x in row["events"]],
                    (source, cut, 0),
                    direction=d,
                )

    def flurry_edge(self):
        if TAG != "815f" or self.stem != "dual":
            return
        idle = self.track(self.idle)["left_mount"]
        base = np.asarray(idle).reshape(4, 4)
        for part, mode in (("", "full"), ("_start", "start"), ("_finish", "finish")):
            k = "chr_atk_dual_flurry" + part + self.suffix
            track = self.track(k)
            target = np.asarray(track["left_mount"]).reshape(4, 4)
            np.testing.assert_allclose(
                target, np.diag([-1, 1, -1, 1]) @ base, atol=1e-6
            )
            track["left_mount"] = idle.copy()
            track["edge815"] = mode

    def legacy(self):
        # A complete attack enters from idle. Segmented spins retain their
        # internal connections and catches keep the projectile in flight.
        if not self.suffix:
            keys = ["chr_atk_" + self.stem] if self.family == "mobile" else []
            if self.stem == "staff_2h":
                keys += ["chr_atk_staff_2h_" + k for k in ("arc", "cone", "line")]
            if self.stem == "scythe":
                keys += ["chr_atk_scythe_reap"]
            for k in keys:
                r = dict(
                    self.row,
                    label=self.kit(self.cam)["labels"][k],
                    adventure=False,
                    mode="attack",
                )
                self.menu[k] = self.initial[k] = r
        for k, r in self.initial.items():
            if not k.startswith("chr_atk_") or r["stem"] != self.stem:
                continue
            if (r.get("variant") == "short") != bool(self.suffix):
                continue
            if re.search(r"_(whirlwind|flurry)_(loop|finish)(?:_short)?$", k):
                continue
            mode = "run" if k == "chr_atk_unarmed_fist_dash" else r.get("mode")
            old = self.read(k)
            n = frames(old)
            ev = self.old[k].get("extras", {}).get("events30", [])
            e = ev[0] if ev else self.cues.get(k, round(n * 0.5))
            if mode in ("run", "jump", "roll"):
                src_key = {
                    "jump": self.jump,
                    "run": self.prefix + "run" + self.suffix,
                    "roll": self.forward,
                }[mode]
                cut = round(n * 0.27)
                end = min(cut + 13, e - 3) if mode != "roll" else 24
                assert end > cut, (k, n, e, cut)
            else:
                src_key, cut, end = self.idle, 2, min(15, max(6, e - 4))
            base = self.read(src_key)
            q, w = original(base, old, cut, end, r, self.b)
            track = None
            if self.family == "mobile":
                track = remount(
                    self.track(k), old, q, r, self.b, w, self.track(src_key)
                )
            if mode == "jump":
                r = dict(r, direction="forward")
            if mode == "roll":
                # The free roll was built from this strike through tick 24.
                q = sample(old, phase(old))
                if self.suffix:
                    q, w = original(base, old, cut, end, r, self.b)
            self.put(k, q, dict(r, mode=mode), k, ev, track, (src_key, cut, 0))

    def generate(self):
        for stem, v in sorted(self.strikes):
            print("Compose", stem, v, flush=True)
            self.setup(stem, v)
            self.cuts()
            self.legacy()
            self.flurry_edge()
        assert len(self.types) == 40
        write(OUT / "trial.json", list(self.edits.values()))
        write(OUT / "routes.json", self.routes)
        write(OUT / "sources.json", list(source_rows()))
        compress(self.d, self.binary, *self.first, [self.clips[k] for k in self.edits])
        return prune(
            m.encode(self.d, self.binary), OUT / "prune.json", count=len(self.clips)
        )

    def player(self):
        segments = []
        pos = 0
        for start, (end, data) in sorted(self.patches.items()):
            if TAG != "815" and "tracks" in data and "parts" in data:
                # Keep inactive pose tables out of the JS object heap. Decode
                # Float64 knots exactly, without quantizing the prop or rig.
                from base64 import b64encode

                for trk in data["tracks"].values():
                    if not isinstance(trk, dict) or "pose" not in trk:
                        continue
                    v = np.asarray(trk["pose"], dtype="<f8")
                    if v.ndim == 2 and v.shape[1] == 7:
                        trk["pose"] = b64encode(v.tobytes()).decode()
                block = "packed815(" + dumps(data) + ")"
            else:
                block = dumps(data)
            segments.extend((self.js[pos:start], block))
            pos = end
        segments.append(self.js[pos:])
        result = "".join(segments)
        if TAG != "815":
            i = result.index(" const p803=new THREE.Vector3()")
            result = (
                result[:i]
                + """ function packed815(kit){
  for(const item of Object.values(kit.tracks)){
   if(typeof item.pose!=='string')continue;
   const raw=item.pose;
   Object.defineProperty(item,'pose',{configurable:true,enumerable:true,get(){
    const bytes=bytes812(raw);
    if(bytes.byteLength%56)throw Error('Invalid tool path');
    const all=new Float64Array(bytes.buffer,bytes.byteOffset,bytes.byteLength/8);
    const decoded=Array.from({length:all.length/7},(_,i)=>all.subarray(i*7,i*7+7));
    Object.defineProperty(item,'pose',{enumerable:true,value:decoded});
    return decoded;
   }});
  }
  return kit;
 }
"""
                + result[i:]
            )
        return result


def assemble(js, ui, dest):
    from motion815_mix import connect

    s = Study(js)
    dest.write_bytes(s.generate())
    print(len(s.clips), "clips", len(s.routes), "paired attacks", flush=True)
    return connect(s.player(), ui, s.routes)
