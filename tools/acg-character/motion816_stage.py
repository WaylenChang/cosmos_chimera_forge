"""Isolated repairs to Amemori 815F. Reuse the reviewed rig and mixer."""

import os

os.environ["ROOM815"] = "815f"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import base64
import json
import socket
import struct
import subprocess
import sys
import tempfile
from copy import deepcopy

import motion815_stage as src
import numpy as np
from motion794_stage import channel_data
from motion807_stage import catalog, compress, dumps, group, profile, prune
from motion810_grips import pose
from motion815_pack import Study as Reader
from motion815_pack import frames, quat
from motion815_stage import ENTRY, Path, control, digest, m, patch, read, write
from motion815_verify import groups

TAG = os.environ.get("ROOM816", "816c")
PORT = {"816": 19673, "816b": 19674, "816c": 19675, "816d": 19676}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = src.STAGE.with_name("motion" + TAG)
HOME = src.HOME.with_name("motion816")
OUT = HOME / TAG
META = STAGE / "816.json"


class Study:
    def __init__(self, stage=src.STAGE):
        self.js = (stage / "studio.js").read_text("utf8")
        self.raw, self.d, self.a = m.read(stage / m.MODEL)
        self.b = profile(self.d, self.a)
        self.menu = catalog(self.js, "combat794")[2]
        self.types = catalog(self.js, "types803")[2]
        self.routes = catalog(self.js, "routes815")[2]
        assert self.routes == read(src.OUT / "routes.json")
        self.clips = {c["name"]: c for c in self.d["animations"]}
        self.old = self.clips.copy()
        self.names = list(pose(self.d, self.a, self.clips["chr_adv_dual_idle"]))
        self.cache, self.groups, self.edits = {}, {}, {}
        assert (
            len(self.types) == 40
            and len(self.clips) == 1653
            and len(self.routes) == 668
        )

    def kit(self, cam):
        if cam not in self.groups:
            self.groups[cam] = groups(self.js, cam)
        return self.groups[cam]

    track = Reader.track

    def read(self, k):
        # Edits must never become a second branch's input.
        self.cache.clear()
        return {n: v.copy() for n, v in Reader.read(self, k).items()}

    def put(self, k, q):
        assert k not in self.edits and k in self.menu, k
        n = frames(q)
        assert n == round(
            float(self.a(self.old[k]["samplers"][0]["input"])[-1].item()) * 30
        )
        for b in self.names:
            v = q[b]
            assert np.isfinite(v).all() and len(v) == n * 4 + 1, (k, b)
            if b not in ("hip", "time"):
                assert np.max(np.abs(np.linalg.norm(v, axis=1) - 1)) < 1e-4, (k, b)
        self.edits[k] = deepcopy(q)

    def export(self):
        binary = bytearray(self.raw[28 + struct.unpack_from("<I", self.raw, 12)[0] :])
        first = len(self.d["accessors"]), len(self.d["bufferViews"]), len(binary)
        updated = []
        for k, q in sorted(self.edits.items()):
            n = frames(q)
            c = self.clips[k]
            extras = c.get("extras", {})
            row = dict(template=k, frames=n, family=self.menu[k]["family"], events=[])
            channel_data(q, self.d, binary, c, row)
            c["extras"] = {**extras, "study": TAG}
            updated.append(c)
            if self.menu[k]["family"] == "heavy":
                track = self.track(k)
                raw = np.asarray(track["pose"])
                rate, rem = divmod(len(raw) - 1, n)
                assert not rem and rate in (4, 8)
                pos = m.sample(q["time"], q["origin"], len(raw))
                rot = m.sample(q["time"], quat(q["rotation"]), len(raw), True)
                track["pose"] = np.c_[pos, m.continuous(rot)]
        compress(self.d, binary, *first, updated)
        return prune(
            m.encode(self.d, binary), OUT / "prune.json", count=len(self.clips)
        )

    def player(self):
        blocks = []
        for cam, kit in self.groups.items():
            if cam == 446:
                start, end, obj = group(self.js, cam)
            else:
                marker = f"const props{cam}=packed815("
                assert self.js.count(marker) == 1, cam
                start = self.js.index(marker) + len(marker)
                obj, end = json.JSONDecoder().raw_decode(self.js, start)
            for k in self.edits:
                if self.menu[k]["camera"] != cam:
                    continue
                tr = deepcopy(kit["tracks"][k])
                if isinstance(tr, dict) and "pose" in tr:
                    path = np.asarray(tr["pose"], dtype="<f8")
                    assert path.shape[1] == 7 and np.isfinite(path).all()
                    tr["pose"] = base64.b64encode(path.tobytes()).decode()
                obj["tracks"][k] = tr
            blocks.append((start, end, dumps(obj)))
        pos = 0
        chunks = []
        for i, j, value in sorted(blocks):
            assert i >= pos
            chunks.extend((self.js[pos:i], value))
            pos = j
        chunks.append(self.js[pos:])
        return connect("".join(chunks))


def connect(js):
    from motion815_stage import once

    # 'now' denotes the next sample. The last shared pose is still a valid
    # decision point even when the next sample is already attack-specific.
    js = once(
        js,
        "if(now<-.001||now>r.tick+.001)return null;",
        "if(now<-.001||now>r.tick+1.001)return null;",
    )
    js = once(
        js,
        "  if(!from?.adventure||from.stem!==to?.stem)return false;\n  if(continue815(v,target)!==null)return false;\n  if(!['idle','crouch'].includes(to?.mode)&&routes815[target.name]?.from!==v.clip.name)return false;\n  const frame=30*v.mixer.existingAction(v.clip).time;",
        """  if(!from)return false;
  if(continue815(v,target)!==null)return false;
  const frame=30*v.mixer.existingAction(v.clip).time;
  const route=routes815[target.name];
  // Keep walking into the low support pose before beginning a rising cut.
  // Never start a draw, a different roll or another jump in mid-air.
  if(route?.from===v.clip.name&&frame+1<route.offset-.001)return true;""",
    )
    if TAG in ("816c", "816d"):
        # Follow the long blade through full extension in the default portrait panel.
        js = once(
            js,
            "   const carry=a.stem==='sword_2h'&&a.adventure;",
            """   const carry=a.stem==='sword_2h'&&a.adventure;
   if(c.name==='chr_atk_sword_2h_front'||c.name==='chr_atk_sword_2h_sweep')scale+=s*.80;
   if(a.stem==='sword_2h'&&(a.mode==='sweep_l'||a.mode==='sweep_r'))scale+=s*.24;""",
        )
    title = "815F · 雨森 持武連招"
    assert js.count(title) == 2
    return js.replace(title, TAG.upper() + " · 雨森 持武連招")


def build():
    import motion816_blades as blades
    import motion816_heavy as heavy
    import motion816_mobile as mobile
    from motion816_support import restore

    pins = read(src.META)
    assert pins["inputs"]["studio.js"].startswith("b6ed39f04988")
    assert pins["inputs"][m.MODEL].startswith("446e8e3e2c07")
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for k, h in (pins["inputs"] | pins["generated"]).items():
            path = src.STAGE / k
            assert digest(path) == h, k
            (dest / k).hardlink_to(path)
        m.room.verify(dest, False, pins, src.URL, ENTRY)
        write(OUT / "baseline.json", pins)
        s = Study(dest)
        for module in (heavy, blades, mobile):
            before = set(s.edits)
            module.apply(s)
            print(module.__name__, len(set(s.edits) - before), flush=True)
        from motion816_heavy_strike import strike

        strike(s)
        if TAG in ("816c", "816d"):
            from motion816_clearance import apply as clear_rolls

            clear_rolls(s)
        restore(s)
        print("Saving", len(s.edits), "takes", flush=True)
        write(OUT / "changes.json", {k: s.menu[k] for k in sorted(s.edits)})
        write(OUT / "routes.json", s.routes)
        new = dest / ("new-" + m.MODEL)
        new.write_bytes(s.export())
        new.replace(dest / m.MODEL)
        pins["inputs"][m.MODEL] = digest(dest / m.MODEL)
        runner = src.once(
            (dest / "verify.cjs").read_text("utf8"), src.URL + "/", URL + "/"
        )
        ui = src.once(
            (dest / "room.js").read_text("utf8"),
            " const presets={",
            """ const presets={
  '軍旗右翻與反擊':'adv_banner_2h_roll_right atk_banner_2h_roll_right adv_banner_2h_idle adv_banner_2h_roll_backward atk_banner_2h_roll_backward',
  '重錘滑握上撈':'adv_axe_hammer_2h_crouch atk_axe_hammer_2h_rise adv_axe_hammer_2h_idle atk_axe_hammer_2h_sweep_r',
  '狙擊槍翻滾反擊':'adv_sniper_2h_line_roll_backward atk_sniper_2h_line_roll_backward adv_sniper_2h_line_idle',""",
        )
        ui = src.once(
            ui,
            "(from.adventure||to.adventure)&&fixed?.launch810?.(id))return;",
            "fixed?.launch810?.(id))return;",
        )
        for k, value in (
            ("studio.js", s.player()),
            ("verify.cjs", runner),
            ("room.js", ui),
        ):
            fresh = dest / ("new-" + k)
            fresh.write_bytes(value.encode())
            subprocess.run(["node", "--check", fresh], check=True)
            fresh.replace(dest / k)
            pins["generated" if k == "room.js" else "inputs"][k] = digest(dest / k)
        write(dest / META.name, pins)
        write(dest / "stage.json", dict(port=PORT))
        m.room.verify(dest, False, pins, URL, ENTRY)
        dest.rename(STAGE)
    print(URL, pins["inputs"]["studio.js"], pins["inputs"][m.MODEL])


def verify():
    with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
        control.base.verify()
    assert read(OUT / "baseline.json") == read(src.META)
    m.room.verify(src.STAGE, False, read(src.META), src.URL, ENTRY)
    print("Verified", TAG, URL)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
            m.room.verify(STAGE, False, read(META), URL, ENTRY)
            control.base.serve()
    elif "--verify" in sys.argv:
        verify()
    else:
        build()
