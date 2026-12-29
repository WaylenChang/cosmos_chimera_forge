"""Isolated Amemori study based on the served 820D pair."""

import os

os.environ["ROOM820"] = "820d"
import motion820_stage as parent
from motion820_stage import (
    c,
    m,
    read,
    write,
    digest,
    patch,
    control,
    ENTRY,
    socket,
    Path,
    src,
    sys,
    subprocess,
    tempfile,
)
import motion821_arms as arms
import numpy as np

TAG = os.getenv("ROOM821", "821e")
PORT = {"821": 19695, "821b": 19696, "821c": 19697, "821d": 19698, "821e": 19699}[TAG]
STAGE = parent.STAGE.with_name("motion" + TAG)
HOME = parent.HOME.with_name("motion821")
OUT = HOME / TAG
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "821.json"


def pins820():
    pins = read(parent.META)
    assert (
        pins["inputs"]["studio.js"]
        == "751a740050ab6d25a0707f2f5a4fcc71b4ee217962d9fb5a7807dbd2c94a893e"
    )
    assert (
        pins["inputs"][m.MODEL]
        == "6789e30278245ddbd2f0ca993a0beb48cf7193c58de0329530defbeb6a5b48f3"
    )
    return pins


def connect(js):
    title = "820D · 雨森 持武連招"
    assert js.count(title) == 2
    carry = "   const carry=a.stem==='sword_2h'&&a.adventure;"
    js = src.once(
        js,
        carry,
        carry
        + """
   if(a.mode==='rise'&&a.stem==='axe_1h')scale+=s*.21;
   if(a.mode==='rise'&&a.stem==='sword_2h')scale+=s*.12;""",
    )
    return js.replace(title, TAG.upper() + title[4:])


def integrate(s):
    import motion821_heavy
    import motion821_blades
    import motion821_ranged

    modules = (motion821_heavy, motion821_blades, motion821_ranged)
    owners = {}
    for k, r in s.menu.items():
        assert sum(mod.owns(r) for mod in modules) == int(r["family"] != "unarmed")
    for mod in modules:
        before = set(s.edits)
        mod.apply(s)
        keys = sorted(set(s.edits) - before)
        assert all(mod.owns(s.menu[k]) for k in keys)
        owners[mod.__name__] = keys
        print(mod.__name__, len(keys), flush=True)
    meta = arms.phase_wheel(s)
    write(OUT / "wheel.json", meta)
    owners["arms"] = []
    for i, (k, r) in enumerate(
        sorted(s.menu.items(), key=lambda item: item[0] in s.routes)
    ):
        if r["family"] == "unarmed" or k.startswith("chr_wpn_"):
            continue
        q = s.edits.get(k) or s.read(k)
        old = {b: q[b].copy() for b in arms.LIMBS}
        arms.adjust(s, k, q)
        route = s.routes.get(k)
        if route:
            src = route["from"]
            prev = s.edits.get(src) or s.read(src)
            n = route["tick"] * 4 + 1
            j = route["offset"] * 4
            arms.carry_seam(q, prev, n - 1, j + n - 1, s.b)
            for b in arms.LIMBS:
                q[b][:n] = prev[b][j : j + n]
        delta = max(
            np.max(
                np.minimum(
                    np.linalg.norm(old[b] - q[b], axis=1),
                    np.linalg.norm(old[b] + q[b], axis=1),
                )
            )
            for b in arms.LIMBS
        )
        # Preserve negligible differences in clean poses, except when the
        # source itself changed or a rigid prop followed the grip.
        if (
            delta > 0.002
            or k in s.edits
            or (route and route["from"] in s.edits)
            or r["stem"] == "sling_whirl"
        ):
            owners["arms"].append(k)
            if k not in s.edits:
                s.put(k, q)
        if i % 200 == 0:
            print("Arm reconstruction", i, k, flush=True)
    write(OUT / "owners.json", owners)
    print("Export", len(s.edits), flush=True)


def build():
    pins = pins820()
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for k, h in (pins["inputs"] | pins["generated"]).items():
            original = parent.STAGE / k
            assert digest(original) == h, k
            (dest / k).hardlink_to(original)
        write(OUT / "baseline.json", pins)
        s = c.Study(dest)
        write(
            OUT / "sources821.json",
            {p.name: digest(p) for p in Path(__file__).parent.glob("motion821_*.py")},
        )
        integrate(s)
        write(OUT / "changes.json", {k: s.menu[k] for k in sorted(s.edits)})
        write(OUT / "routes.json", s.routes)
        with patch.multiple(c, TAG=TAG, OUT=OUT, connect=connect):
            new = dest / ("new-" + m.MODEL)
            new.write_bytes(s.export())
            new.replace(dest / m.MODEL)
            pins["inputs"][m.MODEL] = digest(dest / m.MODEL)
            for cam in list(s.groups):
                if cam != 446 and f"const props{cam}=packed815(" not in s.js:
                    assert s.groups[cam] == c.groups(s.js, cam), cam
                    del s.groups[cam]
            player = s.player()
        runner = src.once(
            (dest / "verify.cjs").read_text("utf8"), parent.URL + "/", URL + "/"
        )
        ui = src.once(
            (dest / "room.js").read_text("utf8"),
            " const presets={",
            """ const presets={
  '大劍上撈劈砍':'adv_sword_2h_crouch atk_sword_2h_rise adv_sword_2h_sneak atk_sword_2h_sneak_rise adv_sword_2h_idle atk_sword_2h_sweep_r',
  '斧盾上撈劈砍':'adv_axe_1h_crouch atk_axe_1h_rise adv_axe_1h_sneak atk_axe_1h_sneak_rise adv_axe_1h_idle',
  '雙持上撈與輪斬':'adv_dual_crouch atk_dual_rise adv_dual_idle atk_dual_flurry_start atk_dual_flurry_loop atk_dual_flurry_finish adv_dual_idle',
  '弓身法與反擊':'adv_bow_line_idle adv_bow_line_roll_right atk_bow_line_roll_right adv_bow_line_crouch atk_bow_line_rise adv_bow_line_idle',
  '投石索移動與反擊':'adv_sling_whirl_idle adv_sling_whirl_run atk_sling_whirl_dash adv_sling_whirl_crouch atk_sling_whirl_rise adv_sling_whirl_idle',""",
        )
        for k, value in (
            ("studio.js", player),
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
    assert read(OUT / "baseline.json") == pins820()
    m.room.verify(parent.STAGE, False, pins820(), parent.URL, ENTRY)
    print("Verified", TAG, URL, flush=True)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
            m.room.verify(STAGE, False, read(META), URL, ENTRY)
            control.base.serve()
    elif "--verify" in sys.argv:
        verify()
    elif "--audit" in sys.argv:
        import motion821_audit

        motion821_audit.run()
    else:
        build()
