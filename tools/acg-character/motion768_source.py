"""Replay 428 donor identity and 429 normalized local conversions from the actual files."""

from pathlib import Path
from motion768_audit import OUT, B, FIT, fitted, tracks, h, np, obj, keyed, write, json
import motion429_sources as raw
from motion429_expand import normalized


def main():
    data = keyed(OUT / "lineage.csv")
    inputs = obj(OUT / "inputs.json")
    signatures = {}
    base_hash, _, base = raw.tracks(h.SRC / FIT)
    assert base_hash == inputs["428"]
    a, _, donor = raw.tracks(Path(str(raw.PASS).format("40b")))
    b, _, prior = raw.tracks(Path(str(raw.PASS).format("30")))
    for k, s in data.items():
        if k in base:
            check = raw.compare(k, base[k], donor[k], prior[k])
            assert check["track_sha256"] == s["source_digest"]
            signatures[k] = dict(
                clip=k,
                stage="428",
                proof="pass30 and pass40b donor rotations, constant translation fit",
                sha=check["track_sha256"],
                tracks=check["exact_rotation"],
            )
    del base, donor, prior
    result, metadata = normalized(obj(B / "motion429/rig.json"))
    _, doc, arr = h.read(fitted(429))
    keys = {v["clip"]: v["converted_sha256"] for v in metadata}
    for k, (t, hip, rot) in result.items():
        tt, q = tracks(doc, arr, k)
        assert (
            np.array_equal(tt, t)
            and np.array_equal(q["Hips", "translation"], hip)
            and len(rot) == 53
        )
        assert all(np.array_equal(q[j, "rotation"], v) for j, v in rot.items()), k
        assert keys[k] == data[k]["source_digest"]
        signatures[k] = dict(
            clip=k,
            stage="429",
            proof="drive83 hash, reconstructed clock, hip and rotations exact",
            sha=keys[k],
            tracks=len(rot),
        )
    assert set(signatures) == set(data)
    write(OUT / "source_replay.csv", list(signatures.values()))
    (OUT / "source_pins.json").write_text(
        json.dumps(dict(pass40b=a, pass30=b), indent=2)
    )
    print(len(signatures), len(result), a, b)


if __name__ == "__main__":
    main()
