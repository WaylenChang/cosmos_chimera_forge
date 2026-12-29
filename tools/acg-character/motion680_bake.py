"""Build an independent, replay-matched GLB for game import tests, preserving the room package."""

from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
import csv
import subprocess
import sys
import json
import numpy as np
from motion430_stage import continuous
from motion630_core import read, build, audit, require
from motion670_parity import compare
from motion676_candidate import skin, propose, ARMS, inventory
from motion668_review import ART, PACK
import motion650_hands as hands

from motion666_roll import cases
from motion630_core import skeleton, channels

GLB = "Amemori-428-motions.glb"
EXCEPTIONS = {"chr_jump_land": (678, 679), "chr_dodge_miss": (665, 673)}

ARC = "chr_atk_ranged_arc"
EXCEPTIONS.update({k: (677, 683) for k in cases})
EXCEPTIONS[ARC] = (672, 685)
LEDGE = "chr_ledge_climb_up"
SWORD = "chr_atk_sword_1h_sweep"
FULL = {
    SWORD: (691, 696),
    "chr_atk_cannon_2h_arc": (692, 696),
    "chr_sup_war_banner_plant": (695, 697),
    "chr_atk_blowgun_shot": (694, 698),
    "chr_wpn_blowgun_idle": (694, 698),
}
FIELD = "chr_field_deploy"
BASE = (
    730 if "--recovery" in sys.argv else
    723
    if "--weapons" in sys.argv
    else 715
    if "--archery" in sys.argv
    else 707
    if "--roll" in sys.argv
    else 705
    if "--support" in sys.argv
    else 698
    if "--gear" in sys.argv
    else 690
    if "--climb" in sys.argv
    else 685
)
if BASE >= 690:
    EXCEPTIONS[LEDGE] = (671, 690)

if BASE >= 698:
    EXCEPTIONS.update(FULL)
if BASE >= 705:
    EXCEPTIONS[FIELD] = (701, 705)
if BASE >= 707:
    EXCEPTIONS.update({k: (702, 707) for k in cases})


revised = {}
for trial in (715, 716, 723):
    if BASE < trial:
        continue
    for row in json.loads((ART / f"motion{trial}/trial.json").read_bytes()):
        name = row["clip"]
        require(
            (name in EXCEPTIONS and EXCEPTIONS[name][1] == 716)
            if trial == 723
            else name not in EXCEPTIONS,
            name + " duplicate",
        )
        revised[name] = (row.get("design", 711 if "spear" in name else 709), trial)
        EXCEPTIONS[name] = revised[name]
        FULL[name] = revised[name]


if BASE>=730:
    for k in cases:
        EXCEPTIONS[k]=(729,730)
    for k in ("chr_wpn_spear_2h_block","chr_wpn_spear_2h_idle"):
        EXCEPTIONS[k]=FULL[k]=revised[k]=(728,730)


def equal_time(k, new, old):
    if k in revised and "spear" in k and len(new) > len(old):
        return len(new) == 4 * len(old) - 3 and np.array_equal(new[::4], old)

    if k == SWORD and BASE >= 698:
        return (
            len(new) == 109
            and len(old) == 28
            and np.allclose(new[::4], old, atol=1e-7, rtol=0)
        )
    return np.array_equal(new, old)


def read_stage(patches):
    folder = ART / f"astraArt18/fitting/motion{BASE}"
    raw, d, a = read(folder / "amemori_sumiha.glb")
    digest = sha256(raw).hexdigest()
    require(
        digest
        == json.loads((folder / f"{BASE}.json").read_bytes())["inputs"][
            "amemori_sumiha.glb"
        ],
        "stage",
    )
    nodes, slot = skeleton(d)
    _, parent, arr = read(PACK / GLB)
    orig, idx = skeleton(parent)
    require(nodes == orig, "rest pose")
    for c in d["animations"]:
        k = c["name"]
        if k not in EXCEPTIONS:
            continue
        base = next(z for z in parent["animations"] if z["name"] == k)
        ref = channels(base, idx)
        q = {}
        for (i, p), s in channels(c, slot).items():
            key = (
                nodes[i]["name"]
                if p == "rotation"
                else "hip"
                if nodes[i]["name"] == "Hips"
                else ""
            )
            if (
                BASE >= 707
                and k in cases
                and p == "translation"
                and nodes[i]["name"].endswith("UpperLeg")
            ):
                key = "translation__" + nodes[i]["name"]
            t = ref[i, p]
            require(equal_time(k, a(s["input"]), arr(t["input"])), k + " time")
            if np.array_equal(a(s["output"]), arr(t["output"])):
                continue
            require(
                key
                and (
                    k in (ARC, LEDGE)
                    or k in FULL
                    or (
                        k == FIELD
                        and key
                        in {
                            s + b
                            for s in ("Left", "Right")
                            for b in ("Foot", "UpperLeg", "LowerLeg")
                        }
                    )
                    or key in ARMS
                    or (
                        k in cases and (key == "hip" or (BASE >= 707 and key != "Root"))
                    )
                ),
                k + " " + key,
            )
            q[key] = a(s["output"])
        require(q, k + " unchanged")
        patches[k] = q
    return d, a, digest


def patch(doc, arr, patches):
    extra = {}
    for c in doc["animations"]:
        k = c["name"]
        if k not in patches or k in EXCEPTIONS:
            continue
        q = patches[k]
        seen = set()
        for ch in c["channels"]:
            target = ch["target"]
            b = doc["nodes"][target["node"]]["name"]
            if target["path"] != "rotation" or b not in q:
                continue
            s = c["samplers"][ch["sampler"]]
            require(
                b in ARMS and np.array_equal(arr(s["input"]).ravel(), q["time"]),
                k + " timeline",
            )
            updated = continuous(q[b]).astype("<f4")
            require(updated.shape == arr(s["output"]).shape, k + " shape")
            s["output"] = len(doc["accessors"])
            doc["accessors"].append(dict(type="VEC4"))
            extra[s["output"]] = updated
            seen.add(b)
        require(seen == set(q) - {"time"}, k + " channels")
    return lambda i: extra[i] if i in extra else arr(i)


def corrections():
    skin.setup()
    patches = {}
    for k in inventory():
        q, state = propose(k)
        if k in EXCEPTIONS:
            continue
        if q:
            require(set(q) - {"time"} <= set(ARMS), k)
            patches[k] = q
    return patches


def verify(path, patches):
    _, d, a = read(path)
    _, source, arr = read(PACK / GLB)
    rows = []
    with (ART / "motion438/register.csv").open(encoding="utf-8-sig") as stream:
        data = {r["clip"]: r for r in csv.DictReader(stream)}
    for c, old in zip(d["animations"], source["animations"], strict=True):
        k = c["name"]
        r = data[k]
        require(k == old["name"] and c["channels"] == old["channels"], k + " map")
        tag = EXCEPTIONS[k][1] if k in EXCEPTIONS else int(r["study"])
        path = (
            ART / f"motion{tag}/views/{k}.json"
            if k in EXCEPTIONS
            else (ART / "motion438" / r["image"]).with_suffix(".json")
        )
        frames = json.loads(path.read_bytes())["frames"]
        diff = compare(d, a, c, frames)
        peak = max(v.max() for v in diff.values())
        require(len(diff) == 53 and peak < 0.01, k + " drift " + str(peak))
        for ch in c["channels"]:
            s = c["samplers"][ch["sampler"]]
            t = old["samplers"][ch["sampler"]]
            key = d["nodes"][ch["target"]["node"]]["name"]
            require(equal_time(k, a(s["input"]), arr(t["input"])), k + " grid")
            if ch["target"]["path"] == "translation":
                key = (
                    "hip"
                    if key == "Hips"
                    else "translation__" + key
                    if BASE >= 707 and k in cases
                    else ""
                )
            if key not in patches.get(k, {}):
                require(
                    np.array_equal(a(s["output"]), arr(t["output"])),
                    k + " preservation",
                )
        rows.append(
            dict(
                clip=k,
                room=tag,
                receipt=sha256(path.read_bytes()).hexdigest(),
                keys=len(frames),
                peak_deg=round(peak, 7),
                changed=" ".join(sorted(set(patches.get(k, {})) - {"time"})),
            )
        )
    return rows


def run(test):
    patches = corrections()
    raw = (PACK / GLB).read_bytes()
    doc, arr, stage_digest = read_stage(patches)
    meta = json.loads((PACK / "manifest.json").read_bytes())
    require(
        meta["stage"] == "667" and meta["sha256"] == sha256(raw).hexdigest(), "baseline"
    )
    with TemporaryDirectory(dir=PACK) as td:
        dest = Path(td)
        path = dest / GLB
        a = patch(doc, arr, patches)
        path.write_bytes(build(doc, a))
        _, stats = audit(doc, a, path)
        stats.update(
            parent=meta["sha256"],
            source=stage_digest,
            stage=str(BASE),
            baked=len(patches),
        )
        print(stats, flush=True)
        rows = verify(path, patches)
        require(
            len(rows) == 213
            and len(patches)
            == 67 + (BASE >= 690) + 5 * (BASE >= 698) + (BASE >= 705) + len(revised),
            "room matches",
        )
        print("max replay delta", max(r["peak_deg"] for r in rows), flush=True)
        smoke = json.loads(
            subprocess.check_output(
                ["node", str(Path(__file__).with_name("motion630_play.cjs")), str(path)]
            )
        )
        require(smoke["sha256"] == stats["sha256"], "smoke")
        stats.update(playback=smoke)
        (dest / "manifest.json").write_text(json.dumps(stats, indent=2))
        hands.PACK = hands.OUT = dest
        phases = {}
        if BASE >= 707:
            import motion702_body as roll

            _, fitted, get = read(
                ART / "astraArt18/fitting/motion705/amemori_sumiha.glb"
            )
            for k in cases:
                _, q = roll.tracks(fitted, get, k)
                r, phase = roll.retime(q, k)
                recorded = np.genfromtxt(
                    ART / f"motion702/{k}_phase.csv", delimiter=",", names=True
                )
                require(
                    np.allclose(phase, recorded["source_k120"], rtol=0, atol=0.000001),
                    k + " clock",
                )
                if k != "chr_roll_dodge":
                    require(phase[64] == 64, "unlock event")
                phases[k] = phase
                _, after = roll.tracks(doc, arr, k)
                if BASE>=730:
                    with np.load(ART/f"motion729/F/body/{k}.npz") as support:
                        for b in ("RightUpperLeg","RightLowerLeg","RightFoot"):
                            r[b,"rotation"]=support[b]
                for key, v in after.items():
                    if key[0] == "Hips":
                        continue
                    target = q[key] if key[0] == "Root" else r[key]
                    require(
                        np.array_equal(v, target)
                        or (
                            key[1] == "rotation"
                            and np.max(
                                np.abs(
                                    v
                                    * np.where((v * target).sum(1) < 0, -1, 1)[:, None]
                                    - target
                                )
                            )
                            < 1e-6
                        ),
                        k + " " + str(key),
                    )
        hands.main(phases)
        if test:
            return
        flags = {}
        for row in rows:
            k = row["clip"]
            row["contacts120"] = ""
            if k not in inventory():
                continue
            src = (
                693
                if k == LEDGE and BASE >= 690
                else 682
                if k in cases
                else 678
                if k == "chr_jump_land"
                else 676
            )
            if k in cases and BASE>=730:
                rep=json.loads((ART/f"motion730/{k}-120.json").read_bytes())
                require(rep["source"]==sha256((ART/f"motion729/F/body/{k}.npz").read_bytes()).hexdigest(),"right support")
            elif k in cases and BASE >= 707:
                rep = json.loads((ART / f"motion707/{k}-120.json").read_bytes())
                require(
                    rep["source"]
                    == sha256(
                        (ART / f"motion702/body/{k}.npz").read_bytes()
                    ).hexdigest(),
                    "roll proof",
                )
            elif k == FIELD and BASE >= 705:
                rep = json.loads((ART / f"motion705/{k}-120.json").read_bytes())
                require(
                    rep["source"]
                    == sha256(
                        (ART / f"motion701/body/{k}.npz").read_bytes()
                    ).hexdigest(),
                    "field proof",
                )
            else:
                rep = json.loads((ART / f"motion{src}/{k}.json").read_bytes())
            require(rep["rate"] == 120 and rep["clip"] == k, k)
            if src == 693:
                require(
                    rep["source"]
                    == sha256(
                        (ART / "motion671/hinge" / f"{k}.npz").read_bytes()
                    ).hexdigest(),
                    k + " support",
                )
            if k in cases and BASE < 707:
                require(
                    rep["source"]
                    == sha256((ART / f"motion677/{k}.npz").read_bytes()).hexdigest(),
                    k + " support",
                )
            if k in patches and k not in EXCEPTIONS:
                with np.load(ART / f"motion{src}/{k}.npz") as recorded:
                    require(
                        set(recorded) == set(patches[k])
                        and all(
                            np.array_equal(recorded[b], v)
                            for b, v in patches[k].items()
                        ),
                        k + " evidence",
                    )
            row["contacts120"] = len(rep["hits"])
            if rep["hits"]:
                flags[k] = rep["hits"]
        with (dest / "review.csv").open("w", encoding="utf8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0])
            w.writeheader()
            w.writerows(rows)
        (dest / "contacts.json").write_text(json.dumps(flags, indent=2))
        adapter = json.loads((PACK / "adapter.json").read_bytes())
        require(adapter["glb_sha256"] == meta["sha256"], "adapter")
        adapter.update(
            glb_sha256=stats["sha256"],
            status="Import study with baked arm clearance. Avoid duplicate clearance during single-clip playback. Read review.csv and contacts.json before use.",
        )
        for c in adapter["clips"]:
            k = c["clip"]
            if k in EXCEPTIONS:
                c["study"] = EXCEPTIONS[k][1]
            if BASE >= 690 and k == LEDGE:
                c["controller"] = dict(
                    hips_owns_ascent=True,
                    add_controller_displacement=False,
                    platform_center_m=[0, 0.8775, 0.918],
                    platform_dimensions_m=[2, 1.755, 1.36],
                    first_hold=[12, 30],
                    transfer=[31, 36],
                    second_hold=[37, 40],
                    left_release=42,
                    right_foot_stable=50,
                    left_foot_stable=64,
                )
        (dest / "adapter.json").write_text(
            json.dumps(adapter, ensure_ascii=False, indent=2), encoding="utf8"
        )
        require(not flags, "residual " + str(list(flags)))
        print("residual", list(flags))
        out = PACK / (
            "recovery" if BASE==730 else
            "weapons"
            if BASE == 723
            else "archery"
            if BASE == 715
            else "roll"
            if BASE == 707
            else "support"
            if BASE == 705
            else "gear"
            if BASE >= 698
            else "climb"
            if BASE >= 690
            else "standalone"
        )
        require(not out.exists(), "preserve")
        dest.rename(out)


if __name__ == "__main__":
    run("--test" in sys.argv)
