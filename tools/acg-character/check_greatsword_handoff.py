"""Verify the local greatsword handoff without rebuilding or touching browser state."""
import argparse
import csv
import hashlib
import http.client
import json
import math
import struct
import sys
import zipfile
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
ROOM = ROOT / "tools/character-room/animation-lab/sparring/rebuild"
DATA = ROOT / ".local/rebuild40"
CATALOG = ROOT / "Art/_incoming/motion828/828c/check-1798440722676/catalog.json"
PIN = "8db497c09d0e53713b54758d2799916378000ede5d756b2c14a0925223612c73"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def glb(data):
    magic, version, length, size, kind = struct.unpack_from("<4sIII4s", data)
    require((magic, version, length, kind) == (b"glTF", 2, len(data), b"JSON")
            and 0 < size <= len(data) - 20, "Invalid GLB header")
    return json.loads(data[20:20 + size])


def verify_identity(bank, parent, meta, report, player, expected):
    require(bank != parent, "The candidate is a copy of its parent")
    require(meta["revision"] == 10 and meta["rate"] == 120, "Wrong bank or clock")
    require(parent == meta["motionParent"] == report["parent"], "Wrong motion parent")
    require(bank == expected == report["sha256"] == player["sha256"] == player["duel"]["sha"],
            "Stale or mismatched bank, audit, player or duel")


def catalog_ids(catalog):
    def slots(group):
        return [k for k in catalog[group] if "_sword_2h_" in k]
    ids = slots("actions")
    require(len(set(ids)) == len(ids) == 40 and sorted(ids) == sorted(slots("combo")),
            "828C action and combo IDs differ")
    return sorted(ids)


def verify_routes(doc, ids, player):
    clips = {item["name"]: item["extras"] for item in doc["animations"]}
    require(len(clips) == len(doc["animations"]) == 343, "Duplicate or missing clips")
    public = {k: v for k, v in clips.items() if not v.get("transition")}
    require(sorted(v["id"] for v in public.values()) == sorted(player["ids"]) == ids,
            "Wrong public IDs or missing player slots")
    attacks = {k for k, v in public.items() if "tick" in v["event"]}
    jumps = {k for k, v in public.items() if v["route"].startswith(("atk_jump", "adv_jump"))}
    links = {k for k, v in clips.items() if v.get("combo")}
    require(len(attacks) == 19 and player["pairs"] == len(attacks)**2, "Attack orders missing")
    require(len(jumps) == 8 and len(links) == 289, "Jump or connector coverage changed")
    table = doc["asset"]["extras"]["combinations"]
    exits = {k for k in attacks if public[k]["end"] != "spin"}
    entries = {k for k in attacks if public[k]["start"] != "spin"}
    require(set(table) == exits and len(exits) == len(entries) == 17, "Wrong spin dispatch")
    used = set()
    for src, choices in table.items():
        require(set(choices) == entries, f"Missing target from {src}")
        for dst, key in choices.items():
            row = clips[key]
            require((row["attack"], row["target"]) == (src, dst), f"Misrouted {key}")
            require(public[src]["event"]["tick"] < row["depart"] < public[src]["frames"] - 1
                    and 0 < row["resume"] < public[dst]["event"]["tick"], f"Bad cut in {key}")
            used.add(key)
    require(used == links, "Unreachable connector")
    return clips, attacks, jumps, links


def distances(sample):
    values = sample["mm"] + sample["peak"]
    require(len(sample["mm"]) == len(sample["peak"]) == 2 and
            all(math.isfinite(v) and v >= 0 for v in values), "Invalid sole measurements")
    return sum(sample["mm"]), max(sample["peak"])


def route_steps(clips, table, names):
    """Expand a timely attack queue, including moving spin boundaries."""
    aliases = {}
    for name, clip in clips.items():
        if clip.get("transition") or "tick" not in clip["event"]:
            continue
        for alias in (name, clip["id"], clip["route"]):
            require(aliases.setdefault(alias, name) == name, f"Ambiguous attack {alias}")
    require(len(names) >= 2, "Supply at least two attacks")
    for value in names:
        require(value in aliases, f"Unknown attack {value}")
    queue = [aliases[value] for value in names]
    result = []
    for src, dst in zip(queue, queue[1:]):
        spin_out = clips[src]["end"] == "spin"
        spin_in = clips[dst]["start"] == "spin"
        if spin_out and spin_in:
            result.append(f"{src} -> {dst} | direct moving spin")
            continue
        a = aliases["atk_whirlwind_finish"] if spin_out else src
        b = aliases["atk_whirlwind_start"] if spin_in else dst
        if spin_out:
            result.append(f"{src} -> {a} | direct moving spin")
        key = table[a][b]
        link = clips[key]
        resumed = link["resume"]
        strike = clips[b]["event"]["tick"] - resumed
        result.append(f"{a} -> {b} | {key} | depart {link['depart']}, resume {resumed}, "
                      f"strike {strike} ticks after resume")
        if spin_in:
            result.append(f"{b} -> {dst} | direct moving spin")
    return result


def check_pose(key, clip, row):
    require(row["samples"] == 2 * clip["frames"] - 1, f"{key} lacks midpoint checks")
    require(not row["contacts"] and not row["limbs"] and row["floorMm"] >= 0 and
            row["bodyMm"] >= 0, f"{key} contact or floor failure")
    require(len(row["grip"]) == 2 and all(0 <= g <= 1.5 for g in row["grip"])
            and (row["edge"] or 0) <= 3, f"{key} grip or edge failure")
    for field in ("parent", "fixed", "contact"):
        distances(row[field])
    if clip.get("combo"):
        before, after = row["weight"]
        require(before < .5 < after and 0 <= row["doubleMm"] <= 12, f"{key} support transfer")
    if "landing" in clip:
        info = row["landing"]
        event = clip["landing"]
        push, touch, absorb = info["ticks"]
        require([push, touch, absorb] == [event[k] for k in ("push", "touch", "absorb")]
                and 0 <= push < touch <= info["bothDown"] < absorb < clip["frames"],
                f"{key} touchdown order or marker mismatch")
        knees, hips = info["kneeDeg"], info["pelvisMm"]
        require(hips[0] > hips[1] and all(knees[1][j] > knees[0][j] for j in (0, 1)),
                f"{key} missing knee or hip absorption")
        if clip["route"] == "atk_jump":
            recovery = row["recovery"]
            left, right = recovery["lift"]
            a, b = recovery["leftShare"]
            require(absorb < left < right < clip["frames"] and a < .5 < b,
                    f"{key} solo recovery unloads the wrong leg")


def summarize(rows, keys, jumps=False):
    old, fixed, new, peaks, worse = [], [], [], [], []
    for key in sorted(keys):
        mid = rows[key]["interpolated"]
        a, _ = distances(mid["parent"])
        b, _ = distances(mid["fixed"])
        c, peak = distances(mid["contact"])
        if jumps:
            require(c < a and peak < .5, f"{key} interpolated landing regression")
        old.append(a)
        fixed.append(b)
        new.append(c)
        peaks.append((peak, key))
        if c > a:
            worse.append((key, round(c - a, 4)))
    return mean(old), mean(fixed), mean(new), max(peaks), worse


def verify_bundle(archive, files):
    with zipfile.ZipFile(archive) as bundle:
        require(sorted(bundle.namelist()) == sorted(f.name for f in files), "Wrong package members")
        for file in files:
            require(bundle.read(file.name) == file.read_bytes(), f"Stale package member {file.name}")


def verify_live(paths):
    conn = http.client.HTTPConnection("127.0.0.1", 19831, timeout=10)
    try:
        for url, file in paths.items():
            conn.request("GET", url)
            reply = conn.getresponse()
            require(reply.status == 200 and reply.read() == file.read_bytes(), f"Served mismatch {url}")
    finally:
        conn.close()


def run(live, expected, route):
    work = DATA / "greatsword"
    parent, bank = [DATA / "B" / f"sword_2h_r{rev}.glb" for rev in (9, 10)]
    audit = work / "r10-validation.json"
    browser = work / "r10-player.json"
    demo = work / "greatsword-R10-combos.glb"
    sheet = work / "r10-stance.csv"
    report, player = [json.loads(file.read_bytes()) for file in (audit, browser)]
    payload = bank.read_bytes()
    sha, doc = digest(payload), glb(payload)
    meta = doc["asset"]["extras"]
    verify_identity(sha, digest(parent.read_bytes()), meta, report, player, expected)
    require(meta["control"] == digest((DATA / "B/sword_2h.glb").read_bytes()), "Wrong B control")
    ids = catalog_ids(json.loads(CATALOG.read_bytes()))
    clips, attacks, jumps, links = verify_routes(doc, ids, player)
    for src in attacks:
        for dst in attacks:
            route_steps(clips, meta["combinations"], [src, dst])
    rows = report["clips"]
    require(set(rows) == attacks | jumps | links and len(rows) == 312, "Incomplete audit")
    require(max(report["seam"], player["peak"], player["duel"]["peak"]) < 1e-5, "Broken seam")
    for k, row in rows.items():
        require((k in jumps) == ("landing" in clips[k]), f"{k} missing landing markers")
        check_pose(k, clips[k], row)
    with sheet.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        width = len(next(reader))
        lines = list(reader)
        require(all(len(line) == width for line in lines) and
                sorted(line[0] for line in lines) == sorted(rows), "CSV scope")
    baked = glb(demo.read_bytes())
    require(baked["asset"]["extras"]["source"] == sha and
            len({a["name"] for a in baked["animations"]}) == len(baked["animations"]) == 9,
            "Wrong combo reel")
    verify_bundle(work / "greatsword-R10.zip", [bank, demo, sheet, audit, browser, ROOM / "landing10.md"])
    if live:
        paths = {"/": ROOM / "index.html", "/compare": ROOM / "compare.html",
                 "/B/" + bank.name: bank, "/B/" + parent.name: parent}
        paths.update({"/" + name: ROOM / name for name in ("versions.js", "compare.js", "exchange.js")})
        verify_live(paths)
    print(f"R10 {sha} | 40 IDs | 361 orders | {sum(v['samples'] for v in rows.values())} pose samples")
    for label, group in (("jumps", jumps), ("links", links)):
        a, b, c, (peak, key), worse = summarize(rows, group, label == "jumps")
        print(f"{len(group)} {label} at 240 Hz | mean cumulative mm R9 {a:.3f}, "
              f"fixed {b:.3f}, actual {c:.3f} | peak {peak:.4f} mm in {key}")
        for name, delta in worse:
            print(f"  Increased contact travel {name} +{delta:.4f} mm")
    if route:
        for step in route_steps(clips, meta["combinations"], route):
            print(step)
    print("Local bundle and receipts match." + (" Served bytes match." if live else " Live room unchecked."))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--live", action="store_true", help="Also compare the running 19831 player and banks")
    cli.add_argument("--expected", default=PIN, help="Independently reviewed R10 SHA-256, default is the handoff")
    cli.add_argument("--route", nargs="+", metavar="ATTACK",
                     help="Resolve an on-time queue by route, public ID or internal clip name")
    args = cli.parse_args()
    try:
        run(args.live, args.expected.lower(), args.route)
    except (OSError, ValueError, TypeError, KeyError, IndexError, StopIteration,
            struct.error, zipfile.BadZipFile, http.client.HTTPException) as exc:
        sys.exit(f"Handoff check failed: {exc}")
