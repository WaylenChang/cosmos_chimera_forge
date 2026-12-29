"""Summarize the independently measured pickup and exchange events."""

from pathlib import Path
import json

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion456"
NOTES = {
    "scope": "Research notes only for independent fitting to Amemori 428. Six IDs including one legacy interaction. No motion tracks are taken from reference footage. No film frames or audio retained. The common timebase is zero-based decoded video frame number. Individual fingers, torque about the forearm, loads and depth are unresolved in every source.",
    "priority": [
        {
            "title": "Nintendo, Link's Awakening, Koholint Island trade",
            "page": "https://zelda.nintendo.com/links-awakening/koholint-island/",
            "url": "https://zelda.nintendo.com/links-awakening/assets/video/koholintIsland_tradingGameDogFood.mp4",
            "finding": "Inspected the canned-food exchange. Dialogue and presentation lack simultaneous ownership of a shared upright cup.",
        },
        {
            "title": "Genshin Impact, Of Drink A-Dreaming",
            "page": "https://wiki.biligame.com/ys/%E3%80%8C%E6%9B%B2%E7%94%9F%E9%85%8C%E5%BE%AE%E6%A2%A6%E3%80%8D",
            "url": "https://www.youtube.com/watch?v=XCPSId-HeHQ",
            "finding": "Event and video lead only. Could not verify a two-person physical handoff or a tabletop grip.",
        },
        {
            "title": "Monster Hunter Wilds, carrying tutorial",
            "page": "https://gamewith.jp/mhwilds/485951",
            "url": "https://img.gamewith.jp/common_movies/5864f055b7a060100a778c007b24f571.mp4",
            "finding": "Dark, obstructed egg sequence and explosion. Cannot establish exact wrist, settled placement or low reach.",
        },
        {
            "title": "Diablo IV",
            "finding": "No usable verified footage for these specific events. Used noncombat human demonstrations.",
        },
    ],
    "sources": {
        "hoh": {
            "page": "https://tars-home.github.io/hohdataset/",
            "title": "HOH, Human Object Handover, example 03",
            "url": "https://tars-home.github.io/hohdataset/assets/03.mp4",
            "fps": 30,
        },
        "cor": {
            "page": "https://corsmal.github.io/data.html",
            "title": "CORSMAL, public multi-view pouring example 4",
            "url": "https://corsmal.github.io/resources/output_4.mp4",
            "fps": 30,
        },
        "xrf": {
            "page": "https://aiotgroup.github.io/XRF55/",
            "title": "XRF55, picking something",
            "url": "https://aiotgroup.github.io/XRF55/images/09.mp4",
            "fps": 25,
        },
        "beach": {
            "page": "https://commons.wikimedia.org/wiki/File:Beach_cleanup_Schiermonnikoog_after_container_loss_MSC_Zoe.webm",
            "title": "Beach cleanup Schiermonnikoog after container loss MSC Zoe",
            "url": "https://www.rovid.nl/def/dco/2019/def-dco-20190105-idjssgli3-web-hd.mp4",
            "fps": 25,
            "credit": "Ministerie van Defensie, Netherlands. Original visible demonstration. The Commons file records Creative Commons Attribution-ShareAlike 4.0.",
            "license": "https://creativecommons.org/licenses/by-sa/4.0/",
        },
    },
    "events": {
        "chr_pickup_kneeling": {
            "source": "beach",
            "page": "https://commons.wikimedia.org/wiki/File:Beach_cleanup_Schiermonnikoog_after_container_loss_MSC_Zoe.webm",
            "title": "Beach cleanup Schiermonnikoog after container loss MSC Zoe",
            "url": "https://www.rovid.nl/def/dco/2019/def-dco-20190105-idjssgli3-web-hd.mp4",
            "fps": 25,
            "credit": "Ministerie van Defensie, Netherlands. Original visible demonstration. The Commons file records Creative Commons Attribution-ShareAlike 4.0.",
            "license": "https://creativecommons.org/licenses/by-sa/4.0/",
            "window": [589, 615],
            "anchor": 601,
            "time_seconds": 24.04,
            "event": "Low reach toward white debris on sand. Approach 595. Open hand 599. Target covered 601. Hand retracts inward and upward 603 to 609. Trunk rises slightly by 615.",
            "orientation": "Frontal. Left foot forward and open. Right knee markedly lower. White piece just inside and forward of left boot.",
            "right": "Gloved open palm reaches across the midline, turning down toward the small object, then returns to the bag.",
            "left": "Keeps blue bag open ahead of torso.",
            "limits": "Knee-to-ground pressure and actual grasp obscured. Right boot visible below low knee. A supported kneel, rise to standing and successful transfer inside the bag are unverified. This is an asymmetric low pickup reference.",
            "design": "Design right-knee support and left planted foot separately. Use free hand for stability if omitting bag. Close thumb toward curled index and middle only after reaching the item. Keep item contact through the rise.",
        },
        "chr_interact_pickup": {
            "source": "xrf",
            "page": "https://aiotgroup.github.io/XRF55/",
            "title": "XRF55, picking something",
            "url": "https://aiotgroup.github.io/XRF55/images/09.mp4",
            "fps": 25,
            "window": [35, 112],
            "anchor": 61,
            "time_seconds": 2.44,
            "event": "Right step and gaze down. Hip hinges 42 to 54, hand reaches cap by 61, lift apparent 64 to 67, extension by 78, elbow gathers 86 and wrist lowers by 112.",
            "orientation": "Actor faces screen right and slightly toward camera. Soft dark cap lies beyond the lead right foot.",
            "right": "Hand approaches nearly vertically from just above the cap, pulls it up near right shin, then flexes elbow toward waist.",
            "left": "Hangs at far side and disappears behind trunk at deepest bend.",
            "limits": "Contact is bracketed. Compression of cap obscures fingers. This motion does not establish a kneel.",
            "design": "Retain the independent 428 ev_release frame 10. Author the grasp near that marker and the lift afterward. Use a separate prop without the hand clipping the ground.",
        },
        "chr_pickup_table": {
            "source": "hoh",
            "page": "https://tars-home.github.io/hohdataset/",
            "title": "HOH, Human Object Handover, example 03",
            "url": "https://tars-home.github.io/hohdataset/assets/03.mp4",
            "fps": 30,
            "window": [44, 60],
            "anchor": 48,
            "time_seconds": 1.6,
            "event": "Cup upright on small round tabletop at 44, first upward displacement 48, clear at 52 to 60.",
            "orientation": "Upper-right RGB. Actor on screen right faces the opposite person at left. Cup low ahead of pelvis.",
            "right": "Approach to lower wall already completed. Hand rises under or around base with elbow flexion.",
            "left": "Remains on thigh.",
            "limits": "Seated. No initial reach shown and base partly hidden. Black tabletop in oblique RGB is clearer than the center reconstruction.",
            "design": "Use a stable level base until grasp and a one-handed vertical lift with a short clearance interval. Design standing stance independently.",
            "alternative": {
                "source": "cor",
                "window": [145, 166],
                "event": "Seated two-hand lift. Left stabilizes a glass. Right palm approaches by 150, both close by 156. Base lifts by 161 to 166. Use only when two-hand handling is intended.",
            },
        },
        "chr_putdown": {
            "source": "cor",
            "page": "https://corsmal.github.io/data.html",
            "title": "CORSMAL, public multi-view pouring example 4",
            "url": "https://corsmal.github.io/resources/output_4.mp4",
            "fps": 30,
            "window": [123, 150],
            "anchor": 137,
            "time_seconds": 4.5667,
            "event": "Pitcher tilted and supported at 123, moves down and becomes upright by 134. Base stationary 137 through 150. Release occurs between 141 and 145.",
            "orientation": "Front RGB. Pitcher descends toward actor right on a table, screen left of the second glass.",
            "right": "Rotates handle to restore upright orientation, keeps weight supported at contact, then fingers clear as wrist travels toward center.",
            "left": "Supports separate glass throughout.",
            "limits": "A seated, single-handed pitcher placement. Not evidence for walking away or bilateral box handling despite the old ACCAD candidate name.",
            "design": "Choose upright handled cup as primary item. Establish no-slip base contact before opening the fingers. Maintain forearm clearance on exit.",
        },
        "chr_coop_pass_drink_a": {
            "source": "hoh",
            "page": "https://tars-home.github.io/hohdataset/",
            "title": "HOH, Human Object Handover, example 03",
            "url": "https://tars-home.github.io/hohdataset/assets/03.mp4",
            "fps": 30,
            "window": [44, 160],
            "anchor": 87,
            "time_seconds": 2.9,
            "event": "Owner A lifts by 52. Carries at 70 to 76. Shared support apparent at 87 and 128. Lower hand releases around 132 and clears by 136.",
            "orientation": "Side center left, facing right. Upper-right RGB right facing left. Target is other person's right hand.",
            "right": "Supports lower half or base and leaves upper gripping region free. Withdraws toward thigh.",
            "left": "Stays near lap or thigh. No second gripping hand visible.",
            "limits": "Seated example. Central reconstruction and upper-right RGB are synchronized panel views of one clip. Holds, fading and repeated frames make real-time transfer duration unreliable. Vessel content unknown. No liquid dynamics inferred.",
            "design": "Support low, keep opening up, allow newly established receiver contact before opening and drawing elbow back.",
        },
        "chr_coop_pass_drink_b": {
            "source": "hoh",
            "page": "https://tars-home.github.io/hohdataset/",
            "title": "HOH, Human Object Handover, example 03",
            "url": "https://tars-home.github.io/hohdataset/assets/03.mp4",
            "fps": 30,
            "window": [44, 160],
            "anchor": 87,
            "time_seconds": 2.9,
            "event": "Receiver B reaches by 70, approaching upper handle at 76, in contact at 87 and 128. Has sole visible control by 136 and draws toward self at 143 to 160.",
            "orientation": "Side center right, facing left. Upper-right RGB left facing right. Target is cup handle facing receiver.",
            "right": "Takes upper handle while giver supports lower wall. Maintains upright orientation through separation.",
            "left": "Stays near lap or thigh. No second gripping hand visible.",
            "limits": "Seated example. Central reconstruction and upper-right RGB are synchronized panel views of one clip. Holds, fading and repeated frames make real-time transfer duration unreliable. Vessel content unknown. No liquid dynamics inferred.",
            "design": "Wrap handle with thumb opposing fingers. Establish grip before taking load. Use the same vessel and synchronized transfer event as A.",
        },
    },
    "pair": {
        "directory": "landmarks.json paired_container",
        "contract": "Shared visible center in each of two panels. Never compare pixel coordinates between panels. Set a single runtime owner, lock a common grip transform at the overlap, hand off once during mutual support, and separate A before translating the cup toward B. The exact instant of weight transfer is a design choice.",
    },
}


def report():
    marks = json.loads((OUT / "landmarks.json").read_bytes())
    assert set(marks["events"]) == set(NOTES["events"])
    for k, phases in marks["events"].items():
        d = NOTES["events"][k]
        d["keys"] = marks["catalog"][k]["keys"]
        d["measurements"] = {}
        for p in phases:
            rows = p["observations"]
            checks = [
                point
                for r in rows
                for point in r["points"].values()
                if "both_in_tolerance" in point
            ]
            assert p["url"] == NOTES["sources"][p["source"]]["url"]
            assert (
                marks["sources"][p["source"]]["fps"]
                == NOTES["sources"][p["source"]]["fps"]
            )
            available = sum(
                all(d is not None for d in z["detector_delta_px"]) for z in checks
            )
            d["measurements"][p["phase"]] = dict(
                frame_ids=[r["frame"] for r in rows],
                manual_joints_checked=len(checks),
                both_available=available,
                both_close=sum(z["both_in_tolerance"] for z in checks),
            )
        print(k, d["measurements"])
        assert d["anchor"] in [r["frame"] for r in phases[0]["observations"]]
    (OUT / "observations.json").write_text(
        json.dumps(NOTES, ensure_ascii=False, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    report()
