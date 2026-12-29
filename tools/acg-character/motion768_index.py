"""Join sampled hand notes with all-key checks and replay the 702 roll phase."""

from motion768_audit import (
    B,
    OUT,
    F,
    FILE,
    h,
    write,
    keyed,
    rows,
    fitted,
    delta,
    tracks,
    R,
    Slerp,
    np,
)

NOTES = """Right open fan swings quickly with forearm. Check the short transition in sequence.
Both palms open and strongly extended to brace. Thumbs project outside.
Right supporting wrist extends. Left remains gently curled.
Right hand spreads at contact. Left remains an open counterbalance.
Both hands cup during the turn. Right fingertips partially foreshorten.
Two compact fists with thumbs over the folded fingers.
Both striking fists retain external thumbs and stacked curled fingers.
Left hand cups inward and right opens a little. No isolated reverse curl.
Right fist stays compact on the fast extension. Thumb wraps across the outside.
Both hands open. The left looks edge-on in the elbow view.
Two relaxed fans with small spacing toward the little fingers.
Both hands brush inward. Left forearm overlaps its own palm in profile.
Loose fingers taper naturally in the side jump.
Similar relaxed fans with slight distal curl on both sides.
Open thumbs and fingers balance the backward jump.
Both arms flex with similar fan shape through the left jump.
Flexed tips form loose cups. No visible finger swap.
Left cup is visible in profile and the right fingertips overlap in projection.
Curved four fingers and separate thumb on both sides.
Hands preserve the shallow cup at the crouch.
Open balance fan. The right fingertips face camera end-on.
Left fingers curve downward and right remain lightly cupped.
Hook-shaped fingers on both sides. No climbing rung in this view.
Closed guard. Thumb sits outside both curled rows.
Right arm extends with fingers flexing. Handholds have no defined geometry here.
Splayed thumb and loose finger fan match the low stride.
Open balances on both wings of the pose.
Four gently bowed fingers form cupped swimming hands.
Both thumbs clear the fan while the arms reach out.
Open paddling posture with modest curl on the four fingers.
Thumb covers outside of index and middle on both fists.
Hands curl more than in the walk. No hard fist.
Fingers spread for bracing. Contact surface is absent in the crop.
Both shallow cups retain space between fingertips.
Hands spread and straighten. Ground is outside the hand crops.
Open hands match the brace intent.
Hands remain partly open for recoil.
Right index singles out the direction. Other three fingers curl.
Right fingers beckon. Open left hand remains separate.
Both open palms show a broad fan. Check the quick wrist change in sequence.
Left hand fans and right reaches forward. Recipient contact untested.
Left cup and extended right fingers fit a brush. Animal absent.
Right index extends distinctly with curled neighbors.
Both hands partly open. Head motion is outside this view.
Mostly straight fingers hold a shallow paddle.
Two softly closed running hands. Thumbs stay free.
Spread fingertips consistent with balance.
Left hand reaches with a wider fan. Right is loose.
Left fingers curl near the palm. Right appears open at its later sample.
Left fingers hook. Right is open at its earlier sample.
Both thumbs fan out and right fingers open for greeting.
The left curls a little and right spreads in the selected moments.
Both hooks curl. No ledge model in this crop.
Loose open hands with bent elbows during recoil.
Left hand retains mild curl as right fingers ease open.
Open balance form visible on both sides.
Open brushes with no visible fingertip crossover. Animal absent.
Loose fists with thumbs separated from tips.
Right fingers reach and the left opens as counterbalance.
Two relaxed hands. No inverted digit visible.
Gently curved rest fans and separated thumbs.
Open offering shape on both hands. Arms are sampled at different times.
Both casting hands have modest tip curl and an open palm.
Shallow paddle shape with extended fingers.
Left fingers softly curl and the right hand opens more on the rise.
Open hands and separated thumbs suit freefall.
Soft fan on both arms in reaction.
Right brush open and left relaxed. Target absent.
Fingers form a relaxed resting fan on both sides.
No hard fist in the swinging hand. Loose symmetrical curl.
Brush side straightens and left stays softly open. Target absent.
Both hands are relaxed and open. Seat absent in this view.
Hands ease away from chair in relaxed open shape. Seat absent.
Both hands open for balance after the landing.
Both palms carry a soft walking curl.
Easy curl retained during turn. No thumb trapped.
Four fingers and thumb stay separated through the low stride.
Slight flexion on both hands, without wrist collapse.
Fingers remain relaxed while sitting. Seat contact outside crop.
Open curved hands on the turn.
Both hands have tapered relaxed curls.
Parted fingers in midair, no isolated hard bend.
Both hands rest with a shallow curl.
Mild walk curl on the two turning hands.
Thumb tip clear on both hands in the turn.
Two relaxed gestures with open thumbs. Chair outside the crop.
Loose walking gesture on both sides.
Softly separated resting fingers. Head motion outside crop.
Low pose shows open palms with modest curl.
Open cupped balance as the actor rises.
Relaxed arms with soft digit flexion while moving left.
Similar relaxed fan maintained moving right.
The backward step retains open walking hands.
Loose balance palms on both sides in the low hold.""".splitlines()


def main():
    lineage = keyed(OUT / "lineage.csv")
    samples = rows(OUT / "samples.csv")
    sides = {(s["clip"], s["side"]): s for s in rows(OUT / "hands.csv")}
    checked = keyed(OUT / "source_replay.csv")
    rapid = {s["clip"] for s in rows(OUT / "continuity.csv")}
    _, ref, read = h.read(fitted(445))
    _, d, arr = h.read(F / FILE)
    results = []
    assert len(NOTES) == len(samples) == len(checked) == len(lineage)
    for row, text in zip(samples, NOTES):
        k = row["clip"]
        item = lineage[k]
        assert item["source_digest"] == checked[k]["sha"]
        assert (
            float(item["raw730_digit_peak"]) < 0.001
            and float(item["max_digit_vs_receipt_deg"]) < 0.001
            and float(item["max_wrist_lower_vs_receipt_deg"]) < 0.001
        )
        action = "Retain verified hand channels."
        if k == "chr_dodge_miss":
            action = "Review fast upper arm at 7 to 8. No wrist reversal at that key."
        if "moveset" in k:
            action = "Review arm speed on the role switch. Local wrist stays smooth."
        shift = float(item["max_digit_vs445_deg"])
        rule = "445 fingers"
        if "roll" in k:
            t, q = tracks(d, arr, k)
            tt, base = tracks(ref, read, k)
            assert np.array_equal(t, tt)
            source = np.genfromtxt(
                B / "motion702" / f"{k}_phase.csv", names=True, delimiter=","
            )["source_k120"]
            keys = np.arange(len(t))

            def motion(b):
                return delta(
                    q[b, "rotation"],
                    Slerp(keys, R.from_quat(base[b, "rotation"]))(source).as_quat(),
                ).max()

            fingers = [s + f + p for s in h.SIDES for f in h.DIGITS for p in h.LINKS]
            shift = max(motion(b) for b in fingers)
            assert shift < 0.001
            rule = "445 fingers evaluated at 702 body phase"
        elif shift > 0.01:
            assert k in {"chr_land_heavy", "chr_ledge_climb_up", "chr_vault_obstacle"}
            rule = "Updated support pose in " + item["room"]
            shift = float(item["max_digit_vs_receipt_deg"])
            action = "Retain extended support wrist. Validate the level contact plane independently."
        results.append(
            dict(
                **item,
                reference=rule,
                reference_max_digit_deg=round(shift, 6),
                image=row["image"],
                row=row["row"],
                left_key=row["Left"],
                right_key=row["Right"],
                five_key_strip=k in rapid,
                observation=text,
                decision=action,
                **{
                    s + "_" + tag: round(float(sides[k, s][tag]), 3)
                    for s in h.SIDES
                    for tag in [
                        "forearm_twist_abs_deg",
                        "wrist_twist_abs_deg",
                        "wrist_swing_deg",
                        "palm_step_deg",
                        "radial_order_min_mm",
                    ]
                },
            )
        )
    write(OUT / "visual.csv", results)
    print(len(results), max(r["reference_max_digit_deg"] for r in results))


if __name__ == "__main__":
    main()
