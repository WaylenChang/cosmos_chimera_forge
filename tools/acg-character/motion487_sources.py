"""Index screen coordinates only. No game images, music or video are included."""

import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = BASE / "motion487"
RECORDS = json.loads(
    r"""[{"id":"chr_mine_pick","event":16,"label":"Two-handed pick lift, crossing the shoulder and return toward a low ledge","url":"https://www.youtube.com/watch?v=SPvZ16v9g24&t=13s","clock":30,"crop":"Portrait playback 540x960 +0+252 540x453 >264x221","direction":"Worker braced toward image right beside a low shelf. Two hands close on one handle. Top end arcs up, then across the camera toward the worker's far shoulder. Bent torso at the shelf. The cutting end sweeps down to image right. The other edge follows overhead.","confidence":"M for torso, helmet, knee and tool silhouette. L for arm, hidden rear hand and boot centers through dark armor. Screen observations do not establish handedness, impact pressure or exact tool depth.","limitations":"Independent mod showcase rather than base gameplay. The clip cuts at 436. The completed near-contact at 399 and the descent at 435 belong to different strokes. The 436–504 front insert confirms two hands and is excluded from coordinate tracks. The dark armor does not admit reliable finger recovery. The adapted motion chooses right hand higher on the handle.","keys":"frame phase head shoulder elbow high_grip low_grip pelvis near_knee near_boot head_eye edge shelf","rows":[[396,"down",[142,141],[114,126],[115,162],[149,178],[135,189],[88,146],[88,179],[87,210],[185,160],[202,197],[203,209]],[399,"near shelf",[136,146],[112,129],[115,162],[133,181],[122,190],[87,148],[88,178],[85,211],[170,169],[181,209],[203,209]],[402,"recoil",[138,129],[110,122],[109,153],[125,173],[112,177],[86,144],[89,178],[85,211],[149,169],[159,205],[203,209]],[405,"start lift",[145,108],[116,114],[109,144],[135,144],[122,155],[86,143],[94,178],[85,211],[148,123],[163,166],[203,209]],[408,"rising",[147,96],[114,107],[109,133],[133,127],[125,144],[91,139],[93,178],[86,211],[145,90],[168,128],[203,209]],[411,"lift",[133,84],[112,101],[109,123],[131,116],[127,131],[97,137],[94,178],[86,211],[143,67],[167,83],[203,209]],[414,"vertical",[144,75],[116,84],[114,103],[135,85],[133,99],[105,136],[95,178],[86,211],[132,40],[160,40],[203,209]],[417,"raise overhead",[136,70],[110,78],[96,79],[122,58],[109,72],[105,134],[95,176],[86,211],[114,35],[140,9],[203,209]],[423,"across shoulder",[122,62],[99,87],[80,62],[98,49],null,[109,135],[97,177],[85,211],null,null,[203,209]],[429,"load",[116,59],[96,84],[67,68],[85,53],null,[108,134],[96,178],[84,211],null,null,[203,209]],[432,"drive",[122,62],[103,75],[89,54],[119,46],null,[107,131],[97,176],[86,211],null,null,[203,209]],[433,"overhead",[147,94],[127,83],[108,74],[159,56],[151,69],[103,131],[95,176],[86,211],[152,27],[186,14],[203,209]],[434,"downswing",[149,92],[117,102],[130,106],[178,103],[174,120],[99,140],[96,178],[85,211],[196,57],[233,71],[203,209]],[435,"near ledge before cut",[149,108],[121,117],[132,145],[167,150],[148,168],[91,142],[96,178],[86,211],[200,128],[220,160],[203,209]]]},{"id":"chr_mine_pick","event":16,"label":"Repeated outcrop strikes behind bulky armor","url":"https://www.youtube.com/watch?v=NroD6l9kf50&t=81s","clock":30,"crop":"640x360 +127+66 305x289 >194x184","direction":"Rear view toward stone at screen left. Shoulder silhouette rises and rotates away from the stone before dropping back into the seam. Bright contact is visible at the outcrop.","confidence":"M for helmet and rock marker. L for shoulder contour, silhouette and timing. No reliable elbow, gripping hand or pick-tip track through the large back equipment.","limitations":"Timing and facing only. Keep character limb geometry independent. A second Forest take at https://www.youtube.com/watch?v=jiR006pBwxU&t=106s also obscures the grip behind equipment. Its flashes around 3220, 3252 and 3284 are about 32 samples apart.","keys":"frame phase helmet shoulder_edge seam flash","rows":[[2430,"near seam",[113,92],[143,102],[82,111],null],[2436,"rotation",[126,95],[150,106],[82,111],null],[2442,"load",[119,86],[144,103],[82,111],null],[2448,"raise",[120,87],[139,109],[82,111],null],[2454,"flash",[116,91],[146,105],[82,111],[80,118]],[2460,"settle",[111,92],[145,103],[82,111],null],[2472,"turn",[120,89],[143,108],[82,111],null],[2484,"raised",[124,83],[140,98],[82,111],null],[2490,"return",[119,94],[149,110],[82,111],null]]},{"id":"chr_craft_forge","event":18,"label":"Hammer blow on glowing metal","url":"https://commons.wikimedia.org/wiki/File:Blacksmith_Working_at_M%C3%B6hk%C3%B6n_Ruukki.webm","clock":25,"crop":"640x360 +100+76 225x239 >298x317. Frame labels at 25 Hz. Original PTS is frame/25 plus approximately 7 ms. See motion429/forge/pose.csv for per-frame point confidence.","direction":"Oblique front. Leaning worker looks down and to image right. Screen-left arm lifts a short hammer, working face down toward the glowing stock on anvil. Screen-right forearm remains by the workpiece.","confidence":"H for glow, M for proximal arm and head, L for moving tool head, wrist and support wrist. Unresolved tool head omitted during blur.","limitations":"Anvil obscures the supporting hand. No foot placement or full rise. Impact occurs between 4098 and 4099 within sampling precision. No verified tong orientation. Source credit and license in motion429/forge/README.md.","keys":"frame phase head shoulder elbow fist hammer support_elbow glow","rows":[[4087,"lift",[194,138],[103,126],[52,202],[104,233],[132,245],[175,233],[138,299]],[4089,"up",[194,138],[103,124],[51,198],[108,208],null,[174,232],[138,299]],[4091,"raised",[193,133],[108,118],[52,193],[107,177],[118,139],[175,229],[138,294]],[4093,"crest",[192,134],[109,117],[51,191],[109,167],[109,108],[174,228],[138,293]],[4095,"start down",[193,133],[108,118],[51,190],[106,190],[107,113],[176,228],[138,292]],[4096,"fall",[192,130],[109,118],[53,195],[110,213],[115,143],[175,228],[138,291]],[4097,"drop",[193,130],[108,118],[53,196],[108,240],null,[175,228],[138,291]],[4098,"near contact",[194,130],[106,119],[53,196],[105,253],[135,280],[175,228],[138,291]],[4099,"contact vicinity",[194,130],[106,119],[53,196],[106,251],[142,280],[175,228],[138,291]],[4100,"rebound",[194,130],[106,119],[53,196],[111,245],[144,278],[175,228],[138,291]],[4101,"withdraw",[194,130],[106,119],[53,196],[115,238],[139,260],[175,228],[138,291]]]},{"id":"chr_cook_camp","event":30,"label":"Ingredient toss into an already lit pot","url":"https://www.youtube.com/watch?v=Voe_9CSy6Gs&t=12s","clock":30,"crop":"640x360 +96+52 304x304 >240x240","direction":"Left-facing profile. The actor stands on image right, the vessel on image left. Isolated toss, splash and steam. The visible hand and far forearm overlap. Camera pushes in during the throw.","confidence":"M for head, near palm, knee and ankle. L for elbow, hip and far side. H for fire, ingredient and splash. Missing side omitted.","limitations":"The shoulder, hand and item overlap until the toss. Matches an ingredient throw and a splash cue. Ignition, pan holding, flipping and stirring are not visible. Do not turn the splash into ignition.","keys":"frame phase head shoulder elbow palm hip knee ankle ingredient rim fire splash","rows":[[381,"carried",[175,110],[179,128],[174,143],[152,144],[174,161],[176,189],[179,211],[160,135],[81,171],[80,203],null],[401,"load",[175,111],[179,130],[172,143],[151,141],[174,161],[176,189],[180,212],[154,136],[80,171],[80,204],null],[406,"airborne",[166,111],[163,130],[150,134],[129,134],[170,158],[166,182],[171,199],[122,123],[88,160],[91,189],null],[411,"reach",[158,116],[163,132],[148,142],[133,152],[171,160],[165,181],[171,199],[101,125],[85,156],[84,187],null],[416,"drop",[158,118],[163,135],[152,149],[137,157],[171,162],[165,183],[171,199],[88,144],[90,159],[87,188],null],[421,"in pot",[162,115],[167,134],[160,145],[149,154],[174,161],[170,181],[171,198],[97,154],[90,159],[86,187],null],[426,"splash",[165,111],[168,132],[168,143],[160,152],[173,161],[170,180],[171,199],null,[90,159],[91,191],[88,141]],[436,"settle",[161,116],[167,134],[169,151],[165,162],[174,165],[173,181],[171,198],[89,155],[90,159],[84,188],null],[451,"steam",[160,116],[166,134],[167,151],[165,162],[173,163],[173,181],[171,198],null,[90,159],[90,189],null]]}]"""
)


def collect():
    raw = json.loads((BASE / "motion459/observations.json").read_bytes())
    (pod,) = [
        r
        for r in raw["records"]
        if r["clip"] == "chr_gather_forage" and r["shot"] == "pod"
    ]
    keys = ["thumb_tip", "index_tip", "pod_joint", "pod_middle"]
    sample = dict(
        id=pod["clip"],
        url=pod["url"],
        clock=30,
        crop=pod["space"],
        event=22,
        label="Selected pod detail from 459",
        direction=pod["action"],
        confidence="Individual high and medium grades are in motion459/observations.json.",
        limitations=pod["limits"],
        keys="frame phase " + " ".join(keys),
        rows=[
            [row["frame"], row["phase"]]
            + [row["points"][k][:2] if k in row["points"] else None for k in keys]
            for row in pod["observations"]
        ],
    )
    return RECORDS + [sample]


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    with (BASE / "motion429/all-actions.csv").open(encoding="utf-8-sig") as f:
        catalogue = {row["clip"]: row for row in csv.DictReader(f)}
    records = collect()
    points = []
    for shot in records:
        assert shot["id"] in catalogue
        keys = shot["keys"].split()[2:]
        for row in shot["rows"]:
            assert len(row) == len(keys) + 2
            for k, v in zip(keys, row[2:]):
                if v is not None:
                    points.append(
                        [
                            shot["id"],
                            shot["url"],
                            row[0],
                            round(row[0] / shot["clock"], 4),
                            row[1],
                            k,
                            *v,
                        ]
                    )
    (OUT / "observations.json").write_text(
        json.dumps(records, indent=2), encoding="utf8"
    )
    with (OUT / "points.csv").open("w", newline="", encoding="utf-8") as f:
        c = csv.writer(f)
        c.writerow(
            ["clip", "url", "frame", "nominal_seconds", "phase", "marker", "x", "y"]
        )
        c.writerows(points)
    print(len(records), sum(len(r["rows"]) for r in records), len(points))


if __name__ == "__main__":
    main()
