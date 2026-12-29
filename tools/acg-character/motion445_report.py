"""Summarise mounted hand evidence independently for both wrists of each reviewed clip."""

import csv
import json
from motion429_rig import require
from motion445_stage import OUT


def read(file):
    with file.open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def run():
    clips = json.loads((OUT / "trial.json").read_bytes())
    wrist = OUT.parent / "motion442"

    def table(rev):
        return {
            (r["clip"], r["side"]): r for r in read(wrist / ("wrist" + rev + ".csv"))
        }

    old, new = table("432"), table("445")
    live = read(OUT / "dressed/overlays.csv")
    require(
        len(clips) == len(live) == 93
        and len(new) == len(old) == 186
        and new.keys() == old.keys(),
        "scope",
    )
    require(sum(int(r["frames"]) for r in live) == 4149, "review length")
    for r in live:
        for s in ("Left", "Right"):
            for k in ("Hand", "Thumb", "Index", "Middle", "Ring", "Little"):
                require(float(r[s + k]) < 0.001, r["clip"] + " " + s + k)
    stats = {}
    for field, cut in [("roll", 95), ("spin", 12), ("bend", 40), ("step", 18)]:
        for version, records in [("432", old), ("445", new)]:
            top = max(records.values(), key=lambda r: float(r["live_" + field]))
            stats[version + "_" + field] = dict(
                maximum=top["live_" + field],
                clip=top["clip"],
                side=top["side"],
                frame=int(top["live_" + field + "_at"]),
                threshold=cut,
                above=sum(float(r["live_" + field]) > cut for r in records.values()),
            )
    (OUT / "dressed/summary.json").write_text(json.dumps(stats, indent=2))
    print(json.dumps(stats))
    (OUT / "README.md").write_text(
        """# Bare-hand clearance trial 445

[93-entry capture](capture/status.html) · [Joint overlays](dressed/overlays.csv) · [Angle checks](dressed/summary.json) · [186 wrist records](../motion442/wrist445.csv) · [Separate skin review](../motion453/capture/status.html)

The actual prop control was set to off. Each step required an absent hand attachment and a matching 445 room receipt. All 93 entries ran from entry with 4,149 fixed steps in total. The two local wrist and 30 local digit rotations per step match the expected interpolated tracks within 0.001 degrees. Arm clearance still moves the upper and lower arms. This test does not judge gesture meaning from orientation agreement.

The five selected front and side frames per clip were inspected. Keep the command palm and tiny-pet supporting hand under review. The summon hand projects over hair near frames 18 to 22. Check the heavy landing wrist at 21, vault at 9 and ledge climb at 50 to 51 with actual supports. The seat, ledge and obstacle are absent from these views. Compare the nearly stationary headings of the four short turn IDs with their turning alternatives. No game controller, target, garment clearance or adoption signoff follows from these sheets.

The peak-angle thresholds are review filters. The 432 comparison kept automatic props, which mapped five actions to optional objects. Do not infer single-variable equivalence for those actions. Grip modes, camera occlusion and collisions remain separate questions.
""",
        encoding="utf8",
    )


if __name__ == "__main__":
    run()
