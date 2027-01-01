"""Verify a batch of portable R3/R4 face packets offline, without executing HTML.

A zero exit status confirms file bindings only. It cannot certify art or playback.
"""

import argparse
import base64
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

MEDIA = ("qa/dialog/dialogue.mp4", "qa/light/motion.mp4", "qa/action/play.mp4")
LIMIT = 128 * 1024 * 1024


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def embedded(text, prefix):
    """Read only the JSON literal following a known assignment."""
    start = text.index(prefix) + len(prefix)
    require(text.find(prefix, start) < 0, f"ambiguous assignment {prefix}")
    return json.JSONDecoder().raw_decode(text, start)[0]


def archive_data(html):
    marker = "data:application/zip;base64,"
    require(html.count(marker) == 1, "expected one evidence archive")
    start = html.index(marker) + len(marker)
    blob = base64.b64decode(html[start:html.index('"', start)], validate=True)
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) <= 1024, "duplicate or excessive ZIP entries")
        require(sum(info.file_size for info in z.infolist()) <= LIMIT, "oversize evidence")
        # Read in memory. No member is written to disk, imported or executed.
        return {name: z.read(name) for name in names}


def verify_packet(role, html, assets):
    members = archive_data(html)
    card = json.loads(members["project/review.json"])
    require(card["schema"] == "compact-1" and card["role"] == role, "wrong review or role")
    require(card == embedded(html, "card="), "witness form uses a different review")
    require(card["assets"] == assets, "model pair missing or stale")
    technical = members["project/technical.json"]
    require(card["proof"]["technical"] == ["technical.json", digest(technical)], "stale technical file")
    report = json.loads(technical)
    for ext in ("glb", "blend"):
        require(report[ext] == assets[f"candidate/{role}.{ext}"], f"wrong {ext} in report")
    bound = report["bound"]
    for name, expected in bound.items():
        if name not in MEDIA:
            require(digest(members[name]) == expected, f"changed evidence {name}")

    def record(name):
        require(name in bound, f"unbound {name}")
        return json.loads(members[name])

    glb = report["glb"]
    verification = record("qa/verification.json")
    pair = [verification["original"], glb]
    require(verification["candidate"] == glb, "stale verification")
    require(record("qa/synced.json")["blend"] == report["blend"], "stale editable source")
    for view in ("front", "3quarter", "side"):
        data = record(f"reviewer/final_{view}.json")
        require(data["model_sha256"] == glb and data["character"] == role, f"stale {view} measurement")
    versions = [name for name in ("qa/R3.json", "qa/R4.json") if name in bound]
    require(len(versions) == 1 and record(versions[0])["hashes"] == pair, "missing or stale surface report")
    require(record("qa/dialog/summary.json")["sha"] == glb, "stale dialogue")
    require(record("qa/light/light.json")["models"] == pair, "stale light comparison")
    action = record("qa/action/index.json")
    require(action["character"] == role and action["glbSha256"] == glb, "stale action")

    videos = [digest(base64.b64decode(m[1], validate=True))
              for m in re.finditer(r'<video\b[^>]*?\bsrc="data:video/mp4;base64,([^"]+)"', html)]
    require(videos == [bound[name] for name in MEDIA] == embedded(html, "hashes="),
            "missing, stale or reordered playback media")
    require(card["proof"]["playback"][1] == videos[0], "unmatched dialogue")
    watches = [key for key in bound if re.fullmatch(r"watch[^/]*/report\.json", key)]
    require(len(watches) == 1, "expected one current playback report")
    watch = record(watches[0])
    require(watch["glb"] == glb and [c["mp4Sha256"] for c in watch["clips"]] == videos,
            "stale playback report")
    if "qa/R4.json" in bound:
        exact = record("qa/exact4.json")
        require(exact["glb"] == glb and exact["blend"] == report["blend"], "stale R4 pair")
        require(record("qa/rebound4.json")["hashes"] == pair, "stale band scan")
        paired = record("qa/action/paired.json")
        require(paired["glbSha256"] == glb and paired["mp4Sha256"] == videos[2], "stale paired action")
    if "qa/R4.json" in bound or "qa/angle.json" in members or "const set=" in html or "qa/angle.json" in bound:
        require("qa/angle.json" in bound, "unbound turntable")
        angles = json.loads(members["qa/angle.json"])
        require(angles["sha"] == pair, "stale turntable")
        images = embedded(html, "const set=")
        frames = angles["frames"]
        require([t for t, _ in frames] == list(range(-100, 101, 2)), "incomplete R4 turntable")
        prefix = "data:image/webp;base64,"
        for kind in ("mesh", "GLB", "colour"):
            require(len(images[kind]) == len(frames), f"missing {kind} angles")
            for image, (angle, hashes) in zip(images[kind], frames):
                require(image.startswith(prefix) and
                        digest(base64.b64decode(image[len(prefix):], validate=True)) == hashes[kind],
                        f"stale {kind} at {angle}")
    # Old players counted late buffers under a dropped-frame key. Preserve their raw summary.
    return {"role": role, "bindings": "verified", "recorded_scope": card["scope"],
            "recorded_playback": card["review"]["playback"]["result"],
            "watch_flag": card["review"]["playback"].get("watched_1x"),
            "raw_player_summary": report["playback"]}


def verify(role, folder):
    require(re.fullmatch(r"chr_[a-z0-9_]+", role), "use the full character ID")
    require(folder.is_dir() and not folder.is_symlink(), "invalid role folder")
    files = {}
    for name in (f"{role}.glb", f"{role}.blend", "QA.html"):
        path = folder / name
        require(path.is_file() and not path.is_symlink() and path.stat().st_size, f"missing or linked {name}")
        with path.open("rb") as stream:
            files[name] = dict(size=path.stat().st_size,
                               sha256=hashlib.file_digest(stream, "sha256").hexdigest())
    assets = {"candidate/" + name: item["sha256"] for name, item in files.items() if name != "QA.html"}
    html = (folder / "QA.html").read_bytes()
    require(digest(html) == files["QA.html"]["sha256"], "page changed while reading")
    result = verify_packet(role, html.decode("utf-8"), assets)
    result["files"] = files
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", nargs=2, metavar=("ID", "FOLDER"), action="append", required=True)
    args = parser.parse_args()
    results, seen = [], set()
    for role, directory in args.role:
        try:
            require(role not in seen, "duplicate role")
            seen.add(role)
            results.append(verify(role, Path(directory)))
        except (KeyError, IndexError, TypeError, ValueError, AttributeError, OSError,
                zipfile.BadZipFile, RuntimeError) as exc:
            parser.error(f"{role}: {exc}")
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
