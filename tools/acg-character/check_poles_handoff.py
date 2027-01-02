"""Read-only check of the retained 19831 two-handed mannequin studies.

Default to the local archives, banks and receipts. --live also checks the
running server. No browser, export, network discovery or pose rebuild.
"""
import argparse
import csv
import json
import math
import struct
import sys
import zipfile

from check_greatsword_handoff import DATA, ROOM, ROOT, digest, glb, require, route_steps, verify_live

# Independent review archive pins. A new study needs its own verified receipt.
PINS = {
    "C": "f57abe1b8846c2ea0652e9757d18b93ac1a71e70739580b6fccc7588291fafac",
    "F": "1ec588e26e99924b00e9f21a824bb65dce4082591d0227c1f5b7df99638af8a4",
}
# New comparison scripts are pinned independently of the retained F and G files.
AF_PLAYER = {'compare.js': 'f07a27e3f46667611342677617350312fa92424c16dad757a0b6af3529540453', 'versions.js': '83e296db216e2112aa7e4af9d9a58dc8904ae69409c616bae78fdc4f14964205'}
AE_PLAYER = {'compare.js': '25339edeef22489760b38238b4cee198fb466aba4ecb5cfeeb2062d1205ae16c', 'versions.js': 'a312a2e08a33dad3c96baf29e043367a824a28858cc80c4ca8ca212b286bad68'}
AD_PLAYER = {'compare.js': 'fd53cd706993a8747e147ec73393a991ebb50f8075d6c7646818bc86aef6ab2c', 'versions.js': 'a8c046d9149d2c52f9918bf2770d2ede5e1473aeeafec675dab0a3b2b45d242d'}
AC_PLAYER = {'compare.js': '2d6d2b7b5536702424a51872d3e1aa42f4310301dd3da31bda3273040f1fe252', 'versions.js': 'c2ca3004f66f788bd9b2bea3abea7bdd6ff452c7c5b92e8660099bd74933f9a0'}
AB_PLAYER = {'compare.js': 'd8d1c5be9fc92e60e6e5be17f3c4f8fc9456e1c41661faa834d39a1e3d5b512c', 'versions.js': '195bd1c8713fd58087d13b22b16a7727c15013442c30537149498eea560f3bf9'}
AA_PLAYER = {'compare.js': 'dce1b2227dc194e5227b5690946ef41493fb9c45f0fd04440e1793866938db06', 'versions.js': 'a7cfd583b77653395f87ab7d6340207af12f7bc6f7f7bbb84624e92734667b9c'}
Z_PLAYER = {'compare.js': '29503b367f5fe5e5564006651acf6891284fcff085fbee18c18137f256578cb3', 'versions.js': '74487bddd3ce3ea84326be117f3401a5abab551904e64a0b323f29e47d418052'}
Y_PLAYER = {'compare.js': 'cdfc3cec7c0193cfd44c5719f689638f237f3ae88eb46c26908555a1dc03b7d8', 'versions.js': 'e71d769f1275470cc99c601494e5a1795a331c269e4f05176ae3e2430bda07b5'}
X_PLAYER = {'compare.js': 'cd0637e30472ebd3d1657ac5ccd22a75cd9d31bbed596f7fbba4782026c96aeb', 'versions.js': 'd9297779ffb46ca71dfe7302d0a14bf7554c5e506eb03a1c508e2ff93a405ed9'}
W_PLAYER = {'compare.js': '6606064c932c0d0727914b1a491ecbe14b76ec254c361b4ea901b4316c290199', 'versions.js': '566b2d004c308443fdaae0d9d03910da84af730803f87d9494c21c616974bc56'}
Q_PLAYER = {'compare.js': '12043f2df1fd486ba4f1bc40cd94433719270f660f1dd9d55f5a1f54c192291d', 'versions.js': '911b84c3beab275658e7a7388a5a3fefc6bd1b9f4355feeaaac369e43688a3bd'}
L_PLAYER = {
    "compare.js": "fc846a3d52f6d82c45f378bc3cbd8c5e85614886c1e46ff7b0e8963525dff77b",
    "versions.js": "491bb95b68590fdc57e9bc8f2aba19e6b807add99ec883b9f5cb18533bd36dd6"
}
K_PLAYER = {
    "compare.js": "40a4f539ff7de81614f908d42c5fb2339d7d3fd81ccff2d6a33d1941f3324259",
    "versions.js": "6bab1066992283bac3461e6699cdb861e61650eea45378a2a5696d7874aa6f4a"
}
J_PLAYER = {
    "compare.js": "1942aa79698ba89e82aa549595456fbb909359a0b7ffc877a0512b07d60351ce",
    "versions.js": "5876327c61589f3dafb1de7b173d485c43b4c46df67308a916409dfb3bc06faf"
}
I_PLAYER = {
    "compare.js": "7670e006df301833bad67ff49e1a8401cc76c566256df826e5169bfadbc61177",
    "versions.js": "f6a53278e443563db2c46906c0824883eb27a7bf90a8a280555e496b9a8f42d2"
}
H_PLAYER = {
    "compare.js": "50da24e0bde0c95f2b45f2efde3a9e1ed45482588202942a5fd99cb2e5c5ed4e",
    "versions.js": "5356cd39b627a01e687b72eceeb113cc3e48dbdafe5dbaacb0806181b5887273",
}
G_PLAYER = {
    "compare.js": "7c164ec12bc50924263bdcc9e8070f32ca76a47229d0d894691cb47ac0c85c2c",
    "versions.js": "91ae0aa02c9fd43fd3843b3e5874d02ae8d8297a207a5e5366baff2aa6e67e4c",
    "references.js": "350079f52a22664371589a2bee5c6b71ecb398a9ca55ddaa69d8f853800a5334",
}
# Public actions, attacks, authored links including stance changes.
AXES = {"axe_hammer_2h": (41, 21, 371), "axe_2h": (41, 21, 371)}
LONG = {"spear_2h": (40, 19, 299), "banner_2h": (39, 19, 299),
        "staff_2h": (38, 18, 266), "scythe": (38, 19, 299)}
PLAYER = {"compare.html": "/compare", "index.html": "/", "compare.js": "/compare.js",
          "versions.js": "/versions.js", "references.js": "/references.js", "exchange.js": "/exchange.js"}


def check_cut(key, link, src, dst, clips):
    require(link.get("combo") and (link["attack"], link["target"]) == (src, dst),
            f"{key} belongs to another attack pair")
    require(clips[src]["event"]["tick"] < link["depart"] < clips[src]["frames"] - 1
            and 0 < link["resume"] < clips[dst]["event"]["tick"], f"Bad cut window in {key}")


def check_routes(clips, table, attacks):
    outgoing = {k for k in attacks if clips[k]["end"] != "spin"}
    incoming = {k for k in attacks if clips[k]["start"] != "spin"}
    require(set(table) == outgoing, "Missing or extra moving exit")
    used = set()
    for src, targets in table.items():
        require(set(targets) == incoming, f"Wrong entries for {src}")
        for dst, key in targets.items():
            check_cut(key, clips[key], src, dst, clips)
            used.add(key)
    require(used == {k for k, v in clips.items() if v.get("combo")}, "Unreachable link")
    for a in attacks:
        for b in attacks:
            route_steps(clips, table, [a, b])


def check_sources(clip, source, row):
    motion = clip["motion"]
    n = clip["frames"]
    takes = motion["tracks"]
    actual = [a for a in takes if "entry" not in a]
    require(actual and all(a["pack"] == "Mesh2Motion" and a["license"] == "CC0-1.0"
                           and "sword" not in (a["name"] + a["file"]).lower()
                           and len(a["clock"]) == n for a in actual), f"Bad donors for {clip['id']}")
    hashes = [a["sha256"] for a in actual]
    require(hashes == [a["sha256"] for a in source["tracks"] if "entry" not in a]
            == row["inputHashes"].split(" | "), f"Source ledger mismatch for {clip['id']}")
    video = motion["video"]
    require(bool(video) == bool(source["video"]) == bool(row["movieInput"]), "Unverified movie claim")
    if video:
        require(video["clip"] == row["movieInput"] == source["video"]["clip"]
                and video["sha256"] == row["movieHash"] == source["video"]["sha256"]
                and len(video["clock"]) == len(video["weight"]) == n
                and max(video["weight"]) > 0 and not row["timingReferenceOnly"],
                f"Reference film used as capture in {clip['id']}")
    return {a["sha256"] for a in actual}, int(bool(video))


def check_grip(stem, clip, audit):
    opening = clip.get("guideOpen", [])
    if opening:
        require(len(opening) == clip["frames"] and opening[0] == opening[-1] == 0
                and 0 <= min(opening) < max(opening) <= 1 and clip["method"] in ("release", "seal"),
                f"Unclosed or unexpected release in {clip['id']}")
    if stem in ("spear_2h", "banner_2h") and clip["route"] in ("atk_front", "atk_dash"):
        cm = 7.2 if stem == "spear_2h" else 8.0
        require(opening and audit["release"]["clearMm"] > 0 and len(audit["rearCmRange"]) == 2
                and all(abs(x - cm) < .001 for x in audit["rearCmRange"]),
                f"Tail grip or release changed in {clip['id']}")


def verify_bank(doc, audit, player, solo, stage, stem, ledger):
    meta = doc["asset"]["extras"]
    hashes = audit["hashes"]
    require(meta["stem"] == audit["stem"] == stem and meta["stage"] == stage
            and meta["revision"] == {"C": 13, "F": 18}[stage] and meta["rate"] == 120,
            f"Wrong bank or clock for {stem}")
    require(hashes[stage] == player["digest"] and
            meta["motionParent"] == hashes["N" if stage == "F" else "B"], "Stale bank or parent")
    clips = {a["name"]: a["extras"] for a in doc["animations"]}
    public = {k: v for k, v in clips.items() if not v["transition"]}
    links = set(clips) - set(public)
    attacks = {k for k, v in public.items() if "tick" in v["event"]}
    expected = (AXES | LONG)[stem]
    require(len(clips) == len(doc["animations"]) and (len(public), len(attacks), len(links)) == expected,
            f"Wrong coverage for {stem}")
    require(links == set(audit["transitions"]) and {v["route"] for v in public.values()} == set(audit["public"])
            and sorted(v["id"] for v in public.values()) == sorted(player["compare"]["ids"])
            and len(player["duel"]["cases"]) == 6
            and solo["count"] == len(public) and player["compare"]["pairs"] == audit["orders"] == len(attacks)**2,
            f"Missing playback or audit row for {stem}")
    require(len(audit["prefixErrors"]) == sum("entry" in v for v in public.values())
            and all(0 <= x < 1e-5 for x in [audit["worstSeam"][0], player["compare"]["peak"],
                    player["duel"]["peak"], solo["peak"], *(item[0] for item in audit["prefixErrors"])]), f"Broken seam in {stem}")
    check_routes(clips, meta["combinations"], attacks)
    donors = set()
    films = samples = crossings = 0
    for key, clip in clips.items():
        public_clip = key in public
        row = audit["public"][clip["route"]] if public_clip else audit["transitions"][key]
        require(row["id"] == clip["id"] and row["hz"] == 240 and row["samples"] == 2 * clip["frames"] - 1,
                f"Key or midpoint coverage changed for {key}")
        require(0 <= row["crossingSamples"] <= row["samples"] and
                all(math.isfinite(x) and x >= 0 for x in [row["nativeGripMm"], row["midGripMm"],
                    *row["wristDeg"], *(v["actualMm"] for v in row["shoes"].values())]), f"Bad metric in {key}")
        samples += row["samples"]
        crossings += row["crossingSamples"]
        if stage == "F" and public_clip:
            source = audit["sources"][clip["route"]]
            line = ledger[stem, clip["route"]]
            require(source["id"] == line["id"] == clip["id"], f"Source ID mismatch for {key}")
            used, tracked = check_sources(clip, source, line)
            donors.update(used)
            films += tracked
            check_grip(stem, clip, row)
    if stage == "F":
        require(meta["clockContract"] == hashes["D"], "Wrong dispatch contract")
    print(f"{stage} {stem} | {len(public)} IDs | {len(links)} links | {len(attacks)**2} orders "
          f"| {samples} samples | {crossings} crossings | {films} tracked")
    return donors, films, clips, meta["combinations"]


def check_take(data, name, pin):
    require(digest(data) == pin, f"Source bytes changed for {name}")
    doc = glb(data)
    require(len(doc["nodes"]) == 67 and [a["name"] for a in doc["animations"]] == [name],
            f"Embedded take mismatch for {name}")


def check_inputs(sources, checked):
    cache = ROOT / "Art/_incoming/astraArt18/fitting/drive83/cache"
    for source in sources.values():
        for take in source["tracks"]:
            if "entry" in take:
                continue
            key = (take["file"], take["name"], take["sha256"])
            if key not in checked:
                check_take((cache / take["file"]).read_bytes(), take["name"], take["sha256"])
                checked.add(key)
        video = source["video"]
        if video and video["clip"] not in checked:
            movie = ROOT / ".local/pose-lab" / (video["clip"] + ".mp4")
            require(digest(movie.read_bytes()) == video["sha256"], f"Stale film {movie.name}")
            checked.add(video["clip"])


def run(live=False, route=None, inputs=False):
    checked = set()
    served = {url: ROOM / name for name, url in PLAYER.items()}
    donors = set()
    films = 0
    for stage, families in [("C", AXES | LONG), ("F", LONG)]:
        directory = DATA / "poles" / stage
        archive = directory / f"two-hand-{stage}.zip"
        require(digest(archive.read_bytes()) == PINS[stage], f"Unknown {stage} archive")
        with zipfile.ZipFile(archive) as bundle:
            def same(path):
                name = path.name if stage == "C" else path.relative_to(ROOT).as_posix()
                data = path.read_bytes()
                require(bundle.read(name) == data, f"Unmatched archive member {name}")
                return data

            players = json.loads(same(directory / "players.json"))
            solo = json.loads(same(directory / "solo.json"))
            ledger = {}
            if stage == "F":
                for file in PLAYER:
                    current = ROOM / file
                    if file in AF_PLAYER and digest(current.read_bytes()) == AF_PLAYER[file]:
                        current=DATA/"SingleAF/before"/file
                        require(digest(current.read_bytes())==AE_PLAYER[file],file)
                    if file in AE_PLAYER and digest(current.read_bytes()) == AE_PLAYER[file]:
                        current=DATA/"SingleAE/before"/file
                        require(digest(current.read_bytes())==AD_PLAYER[file],file)
                    if file in AD_PLAYER and digest(current.read_bytes()) == AD_PLAYER[file]:
                        current=DATA/"SingleAD/before"/file
                        require(digest(current.read_bytes())==AC_PLAYER[file],file)
                    if file in AC_PLAYER and digest(current.read_bytes()) == AC_PLAYER[file]:
                        current=DATA/"SingleAC/before"/file
                        require(digest(current.read_bytes())==AB_PLAYER[file],file)
                    if file in AB_PLAYER and digest(current.read_bytes()) == AB_PLAYER[file]:
                        current=DATA/"SingleAB/before"/file
                        require(digest(current.read_bytes())==AA_PLAYER[file],file)
                    if file in AA_PLAYER and digest(current.read_bytes()) == AA_PLAYER[file]:
                        current=DATA/"SingleAA/before"/file
                        require(digest(current.read_bytes())==Z_PLAYER[file],file)
                    if file in Z_PLAYER and digest(current.read_bytes()) == Z_PLAYER[file]:
                        current=DATA/"SingleZ/before"/file
                        require(digest(current.read_bytes())==Y_PLAYER[file],file)
                    if file in Y_PLAYER and digest(current.read_bytes()) == Y_PLAYER[file]:
                        current=DATA/"SingleY/before"/file
                        require(digest(current.read_bytes())==X_PLAYER[file],file)
                    if file in X_PLAYER and digest(current.read_bytes()) == X_PLAYER[file]:
                        current=DATA/"SingleX/before"/file
                        require(digest(current.read_bytes())==W_PLAYER[file],file)
                    if file in W_PLAYER and digest(current.read_bytes()) == W_PLAYER[file]:
                        current=DATA/"SingleW/before"/file
                        require(digest(current.read_bytes())==Q_PLAYER[file],file)
                    if file in Q_PLAYER and digest(current.read_bytes()) == Q_PLAYER[file]:
                        current=DATA/"SingleQ/before"/file
                        require(digest(current.read_bytes())==L_PLAYER[file],file)
                    if file in L_PLAYER and digest(current.read_bytes()) == L_PLAYER[file]:
                        current = DATA / "poles/L/before" / file
                        require(digest(current.read_bytes()) == K_PLAYER[file], f"Changed K control {file}")
                    if file in K_PLAYER and digest(current.read_bytes()) == K_PLAYER[file]:
                        current = DATA / "poles/K/before" / file
                        require(digest(current.read_bytes()) == J_PLAYER[file], f"Changed J control {file}")
                    if file in J_PLAYER and digest(current.read_bytes()) == J_PLAYER[file]:
                        current = DATA / "poles/J/before" / file
                        require(digest(current.read_bytes()) == I_PLAYER[file], f"Changed I control {file}")
                    if file in I_PLAYER and digest(current.read_bytes()) == I_PLAYER[file]:
                        current = DATA / "poles/I/before" / file
                        require(digest(current.read_bytes()) == H_PLAYER[file], f"Changed H control {file}")
                    if file in H_PLAYER and digest(current.read_bytes()) == H_PLAYER[file]:
                        current = DATA / "poles/H/before" / file
                        require(digest(current.read_bytes()) == G_PLAYER[file], f"Changed G control for {file}")
                    if file in G_PLAYER and digest(current.read_bytes()) == G_PLAYER[file]:
                        original = (DATA / "poles/G/before" / file).read_bytes()
                        require(original == bundle.read((ROOM / file).relative_to(ROOT).as_posix()),
                                f"Archived F player mismatch for {file}")
                    else:
                        same(current)
                for file in ("earlier", "elements", "compatibility", "synchronization", "results", "controls"):
                    same(directory / (file + ".json"))
                for row in csv.DictReader(same(directory / "sources.csv").decode("utf-8-sig").splitlines()):
                    require((row["weapon"], row["action"]) not in ledger, "Duplicate source")
                    ledger[row["weapon"], row["action"]] = row
                require(len(ledger) == 155, "Incomplete source mapping")
            for stem in families:
                audit = json.loads(same(directory / (stem + "-audit.json")))
                require(set(audit["hashes"]) == set("0ABC" if stage == "C" else "0ABCDMENF"),
                        f"Missing ancestry for {stem}")
                if inputs and stage == "F":
                    check_inputs(audit["sources"], checked)
                for version, pin in audit["hashes"].items():
                    file = DATA / "B" / f"{stem}_p{version}.glb"
                    data = same(file) if version in (stage, "N") else file.read_bytes()
                    require(digest(data) == pin, f"Wrong retained bytes {file.name}")
                    if version == stage:
                        doc = glb(data)
                    served["/B/" + file.name] = file
                names, count, clips, table = verify_bank(doc, audit, players[stem], solo[stem], stage, stem, ledger)
                donors.update(names)
                films += count
                if route and route[0] == stem and (stage == "F" or stem in AXES):
                    print(*route_steps(clips, table, route[1:]), sep="\n")
    require(len(donors) == 25 and films == 35, "Unexpected source coverage")
    if inputs:
        require(len(checked) == 29, "Expected 25 takes and four tracked movies")
        print("Verified original GLB names and bytes, plus the four local film hashes.")
    if live:
        verify_live(served)
    print(f"Verified C and F archives. {len(donors)} donors, {films} tracked actions. "
          + ("Served files match." if live else "Offline only."))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", action="store_true", help="Verify original 3D donors and tracked movies")
    parser.add_argument("--live", action="store_true", help="Compare the local 19831 server to retained bytes")
    parser.add_argument("--route", nargs="+", metavar="NAME", help="Weapon stem followed by two or more attacks")
    args = parser.parse_args()
    if args.route and (len(args.route) < 3 or args.route[0] not in AXES | LONG):
        parser.error("Use a weapon stem followed by at least two attack names")
    try:
        run(args.live, args.route, args.inputs)
    except (ValueError, OSError, KeyError, TypeError, struct.error, zipfile.BadZipFile) as error:
        sys.exit(f"Pole handoff check failed: {error}")
