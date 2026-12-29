"""Offline audit of Amemori fitting choices. Never starts a room or a job."""
import json
from statistics import mean
from amemori324 import BASE, MANIFEST, verify, require
from resume_cut322 import compare, compression, check_history
from verify_fit63 import digest

STEPS = {"chr_idle": [0, 1, 2], "chr_pet_s": [39, 40, 41],
         "chr_getup": [12, 13, 14, 18, 19, 20], "chr_defeated": [11, 12, 13, 22, 23, 24],
         "chr_dodge_miss": [3, 4, 5, 11, 12, 13]}
KEY = "Knife_pleat026"


def load(version):
    number, variant = version[:3], version[3:]
    folders = [f"{number}_{variant}squat", f"{number}_{variant}checks" + ("323" if number == "323" else "")]
    if version == "322":
        folders = ["322_relative", "322_checks", "322_322checks323"]
    clips = {}
    source = BASE / ("rain82cloth" + variant + number)
    player = digest(source / "studio.js")
    if version == "324F":
        require(player == MANIFEST["inputs"]["studio.js"], "Selected source drift")
    for folder in folders:
        path = BASE / ("focus" + folder)
        receipt = json.loads((path / "served.json").read_bytes())
        require(receipt["studio.js"] == player, folder)
        require(receipt["amemori_sumiha-astra_fit.glb"] == MANIFEST["inputs"]["amemori_sumiha.glb"], folder)
        require((path / "mount.json").read_bytes() == (BASE / "focus324_Fsquat/mount.json").read_bytes(), folder)
        for clip in json.loads((path / "result.json").read_bytes()):
            name = clip["name"]
            require(name not in clips and [r["step"] for r in clip["rows"]] == STEPS[name], name)
            require((path / (clip["id"].split(":")[1] + ".jpg")).stat().st_size > 2000, folder)
            for row in clip["rows"]:
                if name != "chr_idle":
                    check_history(row["slip"])
            clips[name] = clip
    require(clips.keys() == STEPS.keys() and sum(c["advanced"] for c in clips.values()) == 156, version)
    return clips


def check():
    verify()
    print("Study vs control | squat mean chord gain/drop | 026 at 40/41 | getup peak | added/removed contacts")
    for control, trials in [("322", ["323A", "323B", "323C"]), ("323C", ["324F", "324S", "324X"]),
                            ("324F", ["325R", "325H", "325J"])]:
        old = load(control)
        for version in trials:
            clips = load(version)
            added = removed = 0
            for name in STEPS:
                for a, b, lost, new in compare(old[name], clips[name]):
                    added += new
                    removed += lost
                    if version == "325R":
                        require(a["pieces"] == b["pieces"] and not (lost or new), name)
                        for piece in a["pieces"]:
                            for field in ("anchor", "hem"):
                                require(a["extra"][piece][field] == b["extra"][piece][field], (name, piece))
            rows = clips["chr_pet_s"]["rows"]
            values = [compression(a, b, "Over skirt") for a, b in zip(old["chr_pet_s"]["rows"], rows, strict=True)]
            gain, drop = map(mean, zip(*values))
            peak = max(r["extension"]["Over skirt"] for r in clips["chr_getup"]["rows"])
            ext = [r["extra"][KEY]["extension"] for r in rows]
            print(f"{version} vs {control} | {gain:.3f}/{drop:.3f} | {ext[1]:.3f}/{ext[2]:.3f} | {peak:.3f} | {added}/{removed}")
            if version.startswith("325"):
                stages = rows[-1]["stages"][KEY]
                print("  026 at 41, maximum signed row excess (mm):", [(stage, round(max(x for x, _ in data), 3))
                      for stage, data in stages], "drawn", round(ext[-1], 3))


if __name__ == "__main__":
    check()
