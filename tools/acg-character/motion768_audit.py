"""Compare each exported bare motion with the fitted bind, raw donor and actual accepted hand samples."""

from hashlib import sha256
from scipy.spatial.transform import Rotation as R, Slerp
import csv
import json
import numpy as np
from motion666_roll import tracks, order_all
import motion429_hands as h
from motion635_audit import rows, digest

B = h.BASE
F = B / "motion765"
P = B / "motion630/667/recovery"
OUT = B / "motion768"
FILE = "Amemori-428-motions.glb"
FIT = "amemori_sumiha.glb"


def obj(p):
    return json.loads(p.read_bytes())


def write(path, records):
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)


def fitted(n):
    return B / f"astraArt18/fitting/motion{n}" / FIT


def keyed(p, field="clip"):
    return {r[field]: r for r in rows(p)}


def delta(lhs, rhs):
    return np.degrees((R.from_quat(lhs).inv() * R.from_quat(rhs)).magnitude())


def load():
    raw, d, a = h.read(fitted(730))
    assert sha256(raw).hexdigest() == obj(P / "manifest.json")["source"]
    order, inv, patch = h.rig(d, a)
    order_all(d, order)
    lookup = {
        r["clip"]: r
        for r in rows(B / "motion438/register.csv")
        if r["design"].startswith("bare")
    }
    assert len(lookup) == 94
    raw, D, A = h.read(F / FILE)
    assert sha256(raw).hexdigest() == obj(F / "manifest.json")["sha256"]
    return d, a, order, inv, patch, {k: tracks(D, A, k) for k in lookup}, lookup


def prep(q):
    return {b: v for (b, p), v in q.items() if p == "rotation"}


def main():
    OUT.mkdir(exist_ok=True)
    d, a, o, inv, patch, clips, reg = load()
    paths = {
        "765": F / FILE,
        "recovery": P / FILE,
        "428": h.SRC / FIT,
        "429": fitted(429),
        "730": fitted(730),
        "445": fitted(445),
    }
    pins = {k: digest(p) for k, p in paths.items()}
    assert (
        pins["recovery"]
        == obj(F / "manifest.json")["parent"]
        == obj(P / "manifest.json")["sha256"]
    )
    assert pins["428"] == h.MODEL
    proof = keyed(F / "review.csv")
    source = keyed(B / "motion429/sources/actions.csv", "action_id")
    extra = keyed(B / "motion429/expansion/sources/candidates.csv")
    trials = {v["clip"]: v for v in obj(B / "motion429/expansion/trial.json")}
    styles = {(r["clip"], r["side"]): r for r in rows(B / "motion635/wrists.csv")}
    _, D, A = h.read(paths["428"])
    ref = h.rig(D, A)[1]
    assert max(abs(ref[b] - inv[b]).max() for b in ref.keys() & inv.keys()) < 1e-6
    digits = [s + f + link for s in h.SIDES for f in h.DIGITS for link in h.LINKS]
    arms = [s + n for s in h.SIDES for n in ["LowerArm", "Hand"]]
    core = set(obj(B / "motion429/rig.json")["core"]) - set(digits) - {"Root"}
    assert len(core) == 22
    bases = {}
    for ver in ["428", "429", "445", "recovery"]:
        _, D, A = h.read(paths[ver])
        for k, (t, q) in clips.items():
            if ver == "428" and k not in source:
                continue
            tt, x = tracks(D, A, k)
            if ver == "recovery":
                assert (
                    np.array_equal(tt, t)
                    and set(q) == set(x)
                    and all(np.array_equal(q[b], x[b]) for b in q)
                ), k
            elif ver == "445":
                bases[k]["445"] = (tt, prep(x))
            elif ver == "428" or k not in source:
                bases[k] = {"donor": (tt, prep(x))}
            else:
                assert np.array_equal(tt, bases[k]["donor"][0])
                assert all(
                    np.array_equal(v, bases[k]["donor"][1][b])
                    for b, v in prep(x).items()
                )
    out = []
    hands = []
    for k, (t, q) in clips.items():
        try:
            row = proof[k]
            regrow = reg[k]
            capture = B / ("motion" + row["room"]) / "views" / (k + ".json")
            assert digest(capture) == row["receipt"], k
            frames = obj(capture)["frames"]
            keys = np.array([f["time"] for f in frames])
            sel = np.argmin(abs(t[:, None] - keys), axis=0)
            assert abs(t[sel] - keys).max() < 1e-5
            r = prep(q)
            td, qs = bases[k]["donor"]
            tr, game = tracks(d, a, k)
            assert np.array_equal(tr, t)
            fitted_digits = max(delta(game[b, "rotation"], r[b]).max() for b in digits)
            fitted_wrist = max(delta(game[b, "rotation"], r[b]).max() for b in arms)
            ref_t, ref_q = bases[k]["445"]

            def compare(b, x, tt):
                return delta(
                    r[b],
                    x[b]
                    if np.array_equal(t, tt)
                    else Slerp(tt, R.from_quat(x[b]))(
                        np.clip(t, tt[0], tt[-1])
                    ).as_quat(),
                ).max()

            active = [
                b
                for b in sorted(core)
                if delta(qs[b], np.tile(qs[b][0], (len(td), 1))).max() > 0.05
            ]
            match = [b for b in sorted(core) if compare(b, qs, td) < 0.002]
            migrated = [b for b in sorted(core) if b not in match]
            ja = {
                b: np.array([f["joints"][b][3:] for f in frames]) for b in digits + arms
            }
            direct = {b: float(delta(r[b][sel], ja[b]).max()) for b in ja}
            m = h.pose(d["nodes"], o, q, len(t))
            var = {}
            hist = h.measure(k, t, q, m, o, inv, patch, var)
            if k in source:
                s = source[k]
                provenance = "428 fitted pass30/pass40b"
                take = (
                    " ".join(
                        s[z]
                        for z in [
                            "profile_cmu",
                            "profile_source_rows",
                            "profile_library",
                            "profile_run_override",
                        ]
                        if s[z]
                    )
                    or "unresolved"
                )
                license_tag = s["applied_license"]
                sha = s["track_sha256"]
                evidence = "motion429/sources/actions.csv"
                identical = s["profile_exact_core"]
            else:
                s = extra[k]
                sha = s["selected_track_sha256"]
                assert (
                    sha == trials[k]["converted_sha256"]
                    and s["selected_path"] == trials[k]["source_path"]
                )
                provenance = "429 normalized conversion"
                take = s["source_record"]
                license_tag = regrow["applied_license"]
                identical = ""
                evidence = "motion429/expansion/sources/candidates.csv"
            out.append(
                dict(
                    clip=k,
                    room=row["room"],
                    receipt=row["receipt"],
                    keys=len(t),
                    checked_receipt_keys=len(sel),
                    recovery_exact=True,
                    raw730_digit_peak=round(fitted_digits, 6),
                    raw730_wrist_peak=round(fitted_wrist, 6),
                    provenance=provenance,
                    take_or_profile_hint=take,
                    license_record=license_tag,
                    source_digest=sha,
                    evidence=evidence,
                    historical_core22=identical,
                    donor_same_clock=np.array_equal(td, t),
                    donor_core22=len(match),
                    donor_active=len(active),
                    donor_active_equal=len(set(active) & set(match)),
                    changed_from_donor=" ".join(migrated),
                    max_digit_vs445_deg=round(
                        max(compare(b, ref_q, ref_t) for b in digits), 6
                    ),
                    max_digit_vs_receipt_deg=round(max(direct[b] for b in digits), 6),
                    max_wrist_lower_vs_receipt_deg=round(
                        max(direct[b] for b in arms), 6
                    ),
                    gesture_left=styles[k, "Left"]["gesture"],
                    gesture_right=styles[k, "Right"]["gesture"],
                )
            )
            for z in hist:
                side = z["side"]
                style = styles[k, side]
                palm = -(m[side + "Hand"] @ inv[side + "Hand"])[:, :3, 1]
                span = np.degrees(
                    np.arccos(np.clip((palm[1:] * palm[:-1]).sum(1), -1, 1))
                )
                tg = np.stack([var[side + f + "_bend_deg"] for f in h.DIGITS], 1)
                sums = tg[:, 1:].sum(2)
                j = int(
                    np.argmax(
                        np.linalg.norm(sums - sums.mean(0), axis=1)
                        + np.abs(sums).sum(1) * 0.07
                    )
                )
                hand = dict(
                    clip=k,
                    side=side,
                    style=style["gesture"],
                    cue=style["cue"],
                    sample=j,
                    step_key=int(span.argmax() + 1),
                    palm_step_deg=round(span.max(), 3),
                    palm_at_sample=" ".join(map(str, palm[j].round(3))),
                    min_fold_deg=round(tg[:, 1:].min(), 2),
                    max_fold_deg=round(tg[:, 1:].max(), 2),
                    **{
                        f + "_folds": " ".join(map(str, tg[j, i].round(2)))
                        for i, f in enumerate(h.DIGITS)
                    },
                )
                hands.append(hand | z)
        except Exception:
            print("error", k, flush=True)
            raise
    write(OUT / "lineage.csv", out)
    write(OUT / "hands.csv", hands)
    (OUT / "inputs.json").write_text(json.dumps(pins, indent=1))
    print(len(out), len(hands), sum(x["keys"] for x in out), flush=True)


if __name__ == "__main__":
    main()
