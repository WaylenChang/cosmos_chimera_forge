"""Rank visible skin hits from one dressed scan. No collision or acceptance verdict."""

import argparse
import json
import math
import re
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rank(folder, sha256, outfit, region=None, all_hits=False):
    summary = json.loads((folder / "summary.json").read_bytes())
    require(re.fullmatch("[a-f0-9]{64}", sha256) and summary["sha256"] == sha256,
            "wrong candidate")
    require(outfit in ("default", "alternate") and summary["alternative"] is (outfit == "alternate"),
            "wrong outfit")
    files = [folder / "rest.json", *sorted(folder.glob("chr_*.json"))]
    require({p.stem for p in files} == set(summary["peak_by_clip"]), "clip inventory mismatch")
    angles = {tuple(pair) for pair in summary["angles"]}
    if summary["opposite_views_included"]:
        angles |= {((yaw + 180) % 360, -pitch) for yaw, pitch in angles}
    require(angles, "missing views")
    expected = set(summary.get("expected_skin", []))
    rows, keys, tested = [], 0, 0
    for path in files:
        data = json.loads(path.read_bytes())
        name = path.stem
        require(data["clip"] == name and data["sha256"] == sha256 and
                data["angles"] == summary["angles"] and [data["size"]] * 2 == summary["dimensions"],
                f"mixed scan in {name}")
        seen, peaks, worst = set(), {}, {}
        for key, t, views in data["results"]:
            require(type(key) is int and 0 <= key < data["keys"] and key not in seen and
                    math.isfinite(t) and t >= 0, f"bad key in {name}")
            seen.add(key)
            observed = set()
            for yaw, pitch, scale, hits in views:
                require((yaw, pitch) in angles - observed and math.isfinite(scale) and scale > 0,
                        f"bad view in {name} at {key}")
                observed.add((yaw, pitch))
                for area, values in hits.items():
                    pixels = values[0]
                    require(type(pixels) is int and pixels > 0, f"bad pixel count in {name}")
                    peaks[area] = max(pixels, peaks.get(area, 0))
                    if area in expected:
                        continue
                    _, lo, hi = values
                    require(len(lo) == len(hi) == 3 and all(math.isfinite(v) for v in lo + hi)
                            and all(a <= b for a, b in zip(lo, hi)), f"bad bounds in {name}")
                    if region and region != area:
                        continue
                    row = [pixels * scale ** 2, area, name, key, t, yaw, pitch, pixels, lo, hi]
                    if all_hits:
                        rows.append(row)
                    elif area not in worst or row[0] > worst[area][0]:
                        worst[area] = row
        require(peaks == data["peak"] == summary["peak_by_clip"][name], f"peak mismatch in {name}")
        require(len(seen) == data["tested"] > 0, f"missing keys in {name}")
        if name == "rest":
            require(data["keys"] == len(seen) == 1, "invalid rest pose")
        else:
            keys += data["keys"]
            tested += len(seen)
        rows.extend(worst.values())
    require((len(files) - 1, keys, tested) == (summary["clips"], summary["keys"], summary["tested"]),
            "coverage mismatch")
    rows.sort(key=lambda row: -row[0])
    return dict(sha256=sha256, outfit=outfit, clips=summary["clips"], keys=keys, tested=tested,
                coverage="rest" if not keys else "all listed keys" if keys == tested else "sampled",
                expected_skin=sorted(expected), region=region, all_hits=all_hits,
                columns=["projected_mm2", "region", "clip", "key_0based", "seconds", "yaw", "pitch",
                         "pixels", "bind_min_mm", "bind_max_mm"], hits=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--sha256", required=True, help="expected GLB SHA-256")
    parser.add_argument("--outfit", required=True, choices=["default", "alternate"])
    parser.add_argument("--region")
    parser.add_argument("--all-hits", action="store_true", help="keep every hit instead of one peak per clip and region")
    args = parser.parse_args()
    try:
        print(json.dumps(rank(**vars(args)), indent=2, allow_nan=False))
    except (OSError, ValueError, IndexError, TypeError, AttributeError, KeyError) as exc:
        parser.error(str(exc))
