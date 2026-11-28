"""Four-planet forms of the other machines (cosmos_chimera everyday-objects.md#四星球形體, Q-A38 batch 4, works).

Press, WindPump, Crane, PrintingPress, Generator, SewingMachine and Drill for Ocean, Gale, Radiant and Metropolis in
all 8 eras. Slots and footprints are forms_works.py's (base / mechanism / drive / power / trim; floor contact at
z = 0, front -Y; the per-era W x D x H tables are reused so a regional machine takes the same spot as the shared one;
WindPump and Crane stay the 3-5 m roadside field machines of P3-17).
Glow: machine rule, form era only (Steampunk, Future, Wasteland, Ancient through forms_region_machine.engine); fire
glows in every era.

Each region keeps one working tradition; hand-made eras run on hands, feet, animals, water and fire, machine and
high-tech eras put forms_region_machine.engine (motor, boiler, scrap, coil core, rune pillar under the region's
crown) on the same frame:
- Ocean: two-roller cane mill with a push bar, bamboo water-lifting wheel with tube buckets, bamboo shear legs with
  a rattan tackle, batik cap stamping table with a dye vat, bamboo undershot wheel, mat-sewing frame, pump drill.
- Gale: lever press with a clay weight pot on a forked post, shadoof with a clay counterweight, forked-post lever
  crane, calabash stamps on cloth spread on the ground, peg-ringed clay fire hearth, lacing frame, bow drill.
- Radiant: kolhu mortar press with a sweep, Persian wheel with a pot chain under a domed gear house, timber gantry
  with a domed pulley head, block-printing table, domed sweep mill, embroidery frame, bead strap drill.
- Metropolis by era: iron screw press, timber tower, timber jib, platen press, timber water wheel, sewing table,
  brace drill; deco steps, chrome fins and scrap in the later eras.
"""
import math

from mathutils import Matrix

from forms_furniture import flagstone, rock
from forms_machine import beam, bucket, fire, logs, sack, xcyl, xwheel, ycyl
from forms_region_machine import crown, engine, frame, pick, tier
from forms_region_pilot import dome, fins, horn, lash, pegs, petals, steps, zig
from forms_tools import rod
from forms_works import CRANE, DRILL, GEN, PRESS, PRINT, SEW, WINDPUMP, papers
from kit_forms import J, regional
from kit_lib import M, REGIONS

T = Matrix.Translation
TAU = math.tau


def post(p, x, y, h, r, z=0.0):
    """An upright in the region's material: bamboo, carved wood, turned teak, timber; metal in later tiers."""
    g = p.region
    mat = pick(p, {"Ocean": "bamboo", "Gale": "wood", "Radiant": "wood_dark", "Metropolis": "wood"}[g], "metal", "fit")
    p.cyl(r, r * 0.9, h, T((x, y, z)), mat=mat, segs=6)
    if g == "Ocean" and tier(p.era) == "hand":
        for k in (0.3, 0.7):
            p.ring(r * 1.05, r * 0.15, T((x, y, z + h * k)), mat="fit", segs=6)


def fork(p, x, y, h, r):
    """Gale forked post: the beam rests in the crook."""
    post(p, x, y, h * 0.85, r)
    for s in (-1, 1):
        rod(p, (x, y, h * 0.84), (x + s * r * 2.2, y, h), r * 0.7, r * 0.6, mat=pick(p, "wood", "metal", "fit"), segs=5)


def mark_region(p, x, y, z, r):
    """Small region signature at a frame joint."""
    g = p.region
    if g == "Ocean":
        lash(p, r, z, r * 1.2, T((x, y, 0)), segs=6)
    elif g == "Gale":
        pegs(p, r, z, 4, r * 2.5, T((x, y, 0)))
    elif g == "Radiant":
        petals(p, r * 1.2, z, 6, r * 0.8, T((x, y, 0)), tilt=60)
    elif p.era == "Industrial":
        steps(p, r * 4, r * 4, z, 2, r * 0.5, T((x, y, 0)), mat="fit")
    elif tier(p.era) == "high":
        fins(p, r * 1.2, z, z + r * 4, 4, T((x, y, 0)))


def power(p, x, y, s, hand):
    """Hand-made eras run the hand callback; later eras sit an engine at (x, y)."""
    if tier(p.era) == "hand":
        hand()
    else:
        engine(p, x, y, 0, s)


# ================================================================ Press


def press(p, slot):
    e, g = p.era, p.region
    W, D, H = frame(p, PRESS)
    H = max(H, 1.0)
    if g == "Ocean":  # two upright rollers in a teak frame, juice trough below
        if slot == "base":
            p.box((W, D, 0.1), T((0, 0, 0.05)), mat="body", bevel=0.04)
            for sx in (-1, 1):
                post(p, sx * W * 0.4, 0, H * 0.8, 0.05)
            p.box((W, 0.1, 0.1), T((0, 0, H * 0.8)), mat="body", bevel=0)
        elif slot == "mechanism":
            for sx in (-1, 1):
                p.cyl(D * 0.2, D * 0.2, H * 0.55, T((sx * D * 0.21, 0, 0.12)), mat=pick(p, "wood", "metal", "fit"), segs=10)
        elif slot == "drive":
            p.cyl(0.03, 0.03, H * 0.15, T((D * 0.21, 0, H * 0.67)), mat="metal", segs=6)
        elif slot == "power":
            power(p, W * 0.7, D * 0.3, 0.6, lambda: beam(p, (D * 0.21, 0, H * 0.75), (D * 0.21 + J(p, 1.0, 0.1), -0.6, H * 0.72), 0.06, mat="bamboo"))
        else:
            p.box((W * 0.6, 0.2, 0.08), T((0, -D * 0.45, 0.14)), mat="body", bevel=0)
            for sx in (-1, 1):
                horn(p, sx * W * 0.45, 0, H * 0.82, 0.18, sx, mat="accent")
            logs(p, -W * 0.7, -D * 0.3, 0.05, 0.9, 0.03, n=4, mat="bamboo")
    elif g == "Gale":  # lever press: forked post, long beam, clay weight pot, clay basin
        if slot == "base":
            fork(p, -W * 0.45, 0, H, 0.07)
            flagstone(p, W, D, 0.04, 0, mat="clay" if tier(e) == "hand" else "stone", rough=0.15)
        elif slot == "mechanism":
            p.lathe([(0, 0.04), (D * 0.35, 0.05), (D * 0.4, 0.35), (D * 0.38, 0.4)], mat=pick(p, "clay", "metal", "body"), segs=10)
            p.cyl(D * 0.33, D * 0.33, 0.06, T((0, 0, 0.42)), mat="wood", segs=10)
        elif slot == "drive":
            beam(p, (-W * 0.45, 0, H * 0.92), (W * 0.5 + 0.5, 0, J(p, 0.6, 0.15)), 0.09, mat=pick(p, "wood", "metal", "fit"), bevel=0)
        elif slot == "power":
            def pot():
                p.lathe([(0, 0.15), (0.2, 0.2), (0.24, 0.4), (0.12, 0.6)], T((W * 0.5 + 0.45, 0, 0)), mat="clay", segs=8)
                p.tube([(W * 0.5 + 0.45, 0, 0.6), (W * 0.5 + 0.45, 0, 0.7)], 0.012, mat="rope", segs=3)
            power(p, W * 0.7, D * 0.4, 0.6, pot)
        else:
            zig(p, D * 0.41, 0.25, 0.1, 10)
            pegs(p, 0.07, H * 0.5, 4, 0.14, T((-W * 0.45, 0, 0)))
    elif g == "Radiant":  # kolhu: wooden mortar with a pestle turned by a sweep
        R = D * 0.5
        if slot == "base":
            flagstone(p, W * 1.2, W * 1.2, 0.04, 0, mat="sandstone" if tier(e) == "hand" else "stone", rough=0.08)
        elif slot == "mechanism":
            p.lathe([(R * 0.8, 0.04), (R, 0.5), (R * 1.05, 0.8), (R * 0.7, 0.85)], mat=pick(p, "wood_dark", "metal", "body"), segs=10)
        elif slot == "drive":  # pestle leaning in the mortar
            rod(p, (0, 0, 0.6), (0.15, 0.05, H), 0.06, 0.05, mat="wood", segs=6)
        elif slot == "power":
            def sweep():
                beam(p, (0, 0, 0.75), (W * 0.9, -0.2, 0.7), 0.07, mat="wood", bevel=0)
                rod(p, (0.15, 0.05, H), (W * 0.9, -0.2, 0.75), 0.02, mat="rope", segs=3)
            power(p, W * 0.8, D * 0.6, 0.6, sweep)
        else:
            petals(p, R * 1.05, 0.75, 8, 0.07, tilt=70)
            p.lathe([(0, 0), (0.1, 0.01), (0.12, 0.2), (0.08, 0.25)], T((-R - 0.25, -0.2, 0)), mat="brass", segs=8)
    else:  # Metropolis screw press, iron in later eras
        if slot == "base":
            p.box((W, D, 0.12), T((0, 0, 0.06)), mat="body", bevel=0.03)
            for sx in (-1, 1):
                p.box((0.12, D * 0.6, H), T((sx * W * 0.4, 0, H / 2)), mat=pick(p, "wood_dark", "metal", "fit"), bevel=0)
            if e == "Industrial":
                steps(p, W, D * 0.6, H, 3, 0.06, mat="fit")
            else:
                p.box((W, D * 0.6, 0.14), T((0, 0, H)), mat=pick(p, "wood_dark", "metal", "fit"), bevel=0)
        elif slot == "mechanism":
            p.cyl(D * 0.35, D * 0.35, 0.3, T((0, 0, 0.12)), mat=pick(p, "wood", "metal", "body"), segs=12)
        elif slot == "drive":
            p.cyl(0.04, 0.04, H - 0.5, T((0, 0, 0.5)), mat="metal", segs=8)
            p.cyl(D * 0.32, D * 0.32, 0.05, T((0, 0, 0.5)), mat="metal", segs=10)
        elif slot == "power":
            power(p, W * 0.75, 0, 0.6, lambda: rod(p, (-0.45, 0, H * J(p, 0.62, 0.08)), (0.45, 0, H * 0.62), 0.025, mat="wood", segs=6))
        else:
            bucket(p, D * 0.5, -D * 0.5, 0.12, 0.22, mat="wood", hoop="metal")
            mark_region(p, W * 0.4, -D * 0.31, H * 0.5, 0.03)


# ================================================================ WindPump (field machine, 3-5 m)


def wind_pump(p, slot):
    e, g = p.era, p.region
    W, D, H = frame(p, WINDPUMP)
    H = max(H, 3.0)
    t = tier(e)
    if t != "hand":  # region tower with a rotor; the engine stands at its foot as the backup pump
        Ht = H * 0.85
        if slot == "base":
            if g == "Ocean":  # bamboo lattice tower
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        rod(p, (sx * W * 0.35, sy * W * 0.35, 0), (sx * 0.12, sy * 0.12, Ht), 0.05, mat="body", segs=5)
                for z in (Ht * 0.35, Ht * 0.7):
                    lash(p, W * 0.2, z, 0.06, segs=4)
            elif g == "Gale":  # tapering clay tower with beam pegs
                p.lathe([(W * 0.4, 0), (W * 0.32, Ht * 0.6), (W * 0.18, Ht)], mat="clay" if e != "Future" else "body", segs=8)
                for z in (Ht * 0.3, Ht * 0.65):
                    pegs(p, W * 0.32 * (1 - z / Ht * 0.6), z, 6, 0.4)
            elif g == "Radiant":  # stepped masonry tower under a dome
                p.lathe([(W * 0.42, 0), (W * 0.38, Ht * 0.5), (W * 0.3, Ht * 0.52), (W * 0.25, Ht - 0.2)], mat="body", segs=8)
                dome(p, W * 0.28, Ht - 0.2, mat="fit", finial=False, segs=8)
            else:
                if e == "Industrial":
                    steps(p, W * 0.8, W * 0.8, 0, 4, Ht / 4, mat="body", shrink=0.8)
                else:
                    for sx in (-1, 1):
                        for sy in (-1, 1):
                            rod(p, (sx * W * 0.4, sy * W * 0.4, 0), (sx * 0.1, sy * 0.1, Ht), 0.04, mat="metal", segs=4)
                    if t == "high":
                        fins(p, 0.3, Ht * 0.2, Ht * 0.9, 4)
        elif slot == "mechanism":  # rotor facing -Y
            n = {"Ocean": 4, "Gale": 6, "Radiant": 8, "Metropolis": 12 if t == "machine" else 3}[g]
            R = J(p, 1.0, 0.08) * W * 0.45
            c = (0, -0.3, Ht + 0.2)
            for i in range(n):
                a = i * TAU / n
                if g == "Ocean":  # crab-claw sails
                    p.plate([(0, 0), (R * 0.5, R * 0.2), (R, 0.0), (R * 0.6, -R * 0.15)], 0.01, T(c) @ M(rot=(0, -math.degrees(a), 0)), mat="cloth", bevel=0)
                else:
                    p.box((R, 0.02, R * (0.25 if n < 8 else 0.12)), T(c) @ M(rot=(0, -math.degrees(a), 0)) @ T((R / 2, 0, 0)), mat="cloth" if g == "Gale" else "metal", bevel=0)
            ycyl(p, 0.08, 0.2, c, mat="fit")
        elif slot == "drive":  # pump rod down the tower and the tail vane
            rod(p, (0, 0, Ht), (0, 0, 0.3), 0.025, mat="metal", segs=4)
            p.box((0.04, 0.9, 0.04), T((0, 0.45, Ht + 0.2)), mat="metal", bevel=0)
            p.plate([(0, 0), (0.5, 0.2), (0.5, -0.2)], 0.01, T((0, 0.9, Ht + 0.2)) @ M(rot=(0, 0, 90)), mat="accent", bevel=0)
        elif slot == "power":
            engine(p, W * 0.55, -W * 0.3, 0, 0.7)
        else:
            p.box((W * 0.6, 0.35, 0.3), T((0, -W * 0.55, 0.15)), mat="body", bevel=0)  # trough
            crown(p, 0, -0.3, Ht + 0.3 + W * 0.05, 0.12)
        return
    if g == "Ocean":  # bamboo water-lifting wheel with tube buckets over a trough
        R = H * 0.45
        c = (0, 0, R + 0.1)
        if slot == "base":
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rod(p, (sx * 0.2, sy * D * 0.5, 0), (sx * 0.2, 0, c[2]), 0.05, mat="bamboo", segs=5)
        elif slot == "mechanism":
            xwheel(p, R, c, rim="bamboo", hub="bamboo", spokes=8, t=0.04)
        elif slot == "drive":
            for i in range(10):
                a = i * TAU / 10
                rod(p, (0.05, math.cos(a) * R, c[2] + math.sin(a) * R), (0.05, math.cos(a) * R * 0.92 - math.sin(a) * 0.2, c[2] + math.sin(a) * R + math.cos(a) * 0.2), 0.04, mat="bamboo", segs=5)
        elif slot == "power":  # paddles dipping into the stream
            for i in range(8):
                a = i * TAU / 8 + 0.2
                p.box((0.3, 0.02, 0.3), M(loc=(-0.12, math.cos(a) * R, c[2] + math.sin(a) * R), rot=(math.degrees(a), 0, 0)), mat="rattan", bevel=0)
        else:
            beam(p, (0.4, -R * 0.4, c[2] + R * 0.4), (0.4, R * 1.2, 0.6), 0.12, mat="bamboo", bevel=0)  # trough
            for s in (-1, 1):
                horn(p, 0.2 * s, 0, c[2] + 0.05, 0.2, s, mat="accent")
    elif g == "Gale":  # shadoof: forked post, long sweep, clay counterweight, bucket
        if slot == "base":
            fork(p, 0, 0, H * 0.7, 0.1)
            flagstone(p, 1.2, 1.2, 0.04, 0, mat="clay", rough=0.2, x=-W * 0.3)
        elif slot == "mechanism":
            beam(p, (W * 0.35, 0, H * 0.45), (-W * 0.5, 0, H * J(p, 0.95, 0.06)), 0.08, mat="wood", bevel=0)
        elif slot == "drive":
            p.tube([(-W * 0.5, 0, H * 0.95), (-W * 0.5, 0, 0.6)], 0.012, mat="rope", segs=3)
        elif slot == "power":
            p.lathe([(0, 0), (0.25, 0.05), (0.28, 0.25), (0.15, 0.4)], T((W * 0.38, 0, H * 0.45 - 0.45)), mat="clay", segs=8)
        else:
            p.lathe([(0, 0), (0.15, 0.02), (0.18, 0.25)], T((-W * 0.5, 0, 0.35)), mat="hide", segs=8)
            pegs(p, 0.1, H * 0.35, 4, 0.2)
            zig(p, 0.12, H * 0.2, 0.15, 8)
    elif g == "Radiant":  # Persian wheel: vertical pot wheel over the well, gear house with a dome
        R = H * 0.3
        c = (-W * 0.25, 0, R + 0.6)
        if slot == "base":
            p.lathe([(0.9, 0), (0.9, 0.6), (0.75, 0.6), (0.75, 0.05)], T((c[0], 0, 0)), mat="sandstone", segs=10)
            for sy in (-1, 1):
                beam(p, (c[0], sy * 0.6, 0.6), (c[0], sy * 0.6, c[2] + 0.1), 0.1, mat="wood_dark", bevel=0)
        elif slot == "mechanism":
            xwheel(p, R, c, rim="wood", hub="wood_dark", spokes=8, t=0.05)
        elif slot == "drive":  # pot chain
            for i in range(10):
                a = i * TAU / 10
                p.lathe([(0, 0), (0.07, 0.02), (0.08, 0.12), (0.05, 0.16)], T((c[0], math.cos(a) * R * 1.08, c[2] + math.sin(a) * R * 1.08 - 0.08)), mat="clay", segs=6)
        elif slot == "power":  # horizontal gear and the sweep for the bullock
            p.cyl(0.5, 0.5, 0.12, T((W * 0.3, 0, 0.9)), mat="wood", segs=12)
            beam(p, (W * 0.3, 0, 1.0), (W * 0.3 + 1.6, -0.6, 0.95), 0.08, mat="wood", bevel=0)
            post(p, W * 0.3, 0, 1.6, 0.08)
        else:
            dome(p, 0.35, 1.6, T((W * 0.3, 0, 0)), mat="fit", segs=8)
            petals(p, 0.9, 0.55, 8, 0.08, T((c[0], 0, 0)), tilt=70)
    else:  # Metropolis: timber trestle tower with a sail rotor
        Ht = H * 0.85
        if slot == "base":
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rod(p, (sx * W * 0.4, sy * W * 0.4, 0), (sx * 0.12, sy * 0.12, Ht), 0.06, mat="wood", segs=4)
        elif slot == "mechanism":
            R = W * 0.5
            for i in range(4):
                a = i * TAU / 4 + 0.3
                p.box((R, 0.02, R * 0.3), T((0, -0.3, Ht + 0.2)) @ M(rot=(0, -math.degrees(a), 0)) @ T((R / 2, 0, 0)), mat="cloth", bevel=0)
            ycyl(p, 0.08, 0.2, (0, -0.3, Ht + 0.2), mat="wood_dark")
        elif slot == "drive":
            rod(p, (0, 0, Ht), (0, 0, 0.3), 0.03, mat="wood", segs=4)
        elif slot == "power":  # hand pump handle at the foot
            beam(p, (0, -0.1, 0.9), (0.6, -0.1, J(p, 1.1, 0.1)), 0.05, mat="metal", bevel=0)
            p.cyl(0.08, 0.08, 0.9, T((0, -0.1, 0)), mat="metal", segs=8)
        else:
            bucket(p, 0.3, -0.5, 0.15, 0.3, mat="wood", hoop="metal")


# ================================================================ Crane (field machine)


def crane(p, slot):
    e, g = p.era, p.region
    W, D, H = frame(p, CRANE)
    H = max(H, 3.0)
    t = tier(e)
    tip = (W * 0.5, -0.2, H * 0.95)
    if slot == "base":
        if g == "Ocean":  # bamboo shear legs, lashed at the head
            for s in (-1, 1):
                rod(p, (s * 0.8, D * 0.3, 0), (0.2, 0, H), 0.07, mat="body", segs=5)
            lash(p, 0.12, H - 0.15, 0.1, T((0.2, 0, 0)), segs=6)
        elif g == "Gale":  # forked post, the boom rocks in the crook
            fork(p, 0, 0, H * 0.75, 0.12)
            flagstone(p, 1.4, 1.4, 0.05, 0, mat="clay" if t == "hand" else "stone", rough=0.2)
        elif g == "Radiant":  # timber gantry
            for sx in (-1, 1):
                for sy in (-1, 1):
                    beam(p, (sx * W * 0.35, sy * D * 0.4, 0), (sx * W * 0.35, sy * D * 0.4, H * 0.85), 0.12, mat="body", bevel=0)
            for sy in (-1, 1):
                beam(p, (-W * 0.4, sy * D * 0.4, H * 0.85), (W * 0.4, sy * D * 0.4, H * 0.85), 0.12, mat="body", bevel=0)
        else:
            if e == "Industrial":
                steps(p, 1.2, 1.2, 0, 3, 0.15, mat="body")
                p.cyl(0.15, 0.12, H, T((0, 0, 0.45)), mat="metal", segs=8)
            else:
                p.box((0.25, 0.25, H), T((0, 0, H / 2)), mat=pick(p, "wood", "metal", "body"), bevel=0)
                p.box((1.2, 1.2, 0.2), T((0, 0, 0.1)), mat="stone", bevel=0)
    elif slot == "mechanism":  # boom or trolley beam
        if g == "Radiant":
            beam(p, (-W * 0.45, 0, H * 0.92), (W * 0.45, 0, H * 0.92), 0.14, mat=pick(p, "wood_dark", "metal", "fit"), bevel=0)
        elif g == "Gale":
            beam(p, (-W * 0.5, 0, H * 0.5), (W * 0.5, -0.2, H * J(p, 0.95, 0.05)), 0.12, mat=pick(p, "wood", "metal", "fit"), bevel=0)
        else:
            beam(p, (0, 0, H * 0.75), tip, 0.1, mat=pick(p, "bamboo" if g == "Ocean" else "wood", "metal", "fit"), bevel=0)
    elif slot == "drive":  # rope and hook
        x = 0 if g == "Radiant" else tip[0]
        p.tube([(x, -0.2, H * 0.9), (x, -0.2, H * 0.35)], 0.015, mat=pick(p, "rattan" if g == "Ocean" else "rope", "metal", "metal"), segs=3)
        p.tube([(x, -0.2, H * 0.35), (x + 0.08, -0.2, H * 0.3), (x, -0.2, H * 0.26)], 0.02, mat="metal", segs=4)
    elif slot == "power":
        def muscle():
            if g == "Gale":  # clay counterweight pot on the short end
                p.lathe([(0, 0), (0.3, 0.05), (0.35, 0.3), (0.2, 0.45)], T((-W * 0.5, 0, H * 0.5 - 0.5)), mat="clay", segs=8)
            elif g == "Radiant":  # winch drum on the gantry legs
                xcyl(p, 0.15, W * 0.6, (0, D * 0.4, 1.0), mat="wood", segs=8)
                for sx in (-1, 1):
                    beam(p, (sx * W * 0.25, D * 0.4, 1.0), (sx * W * 0.25, D * 0.4 - 0.4, 1.0), 0.04, mat="wood", bevel=0)
            else:  # hauling rope to a stake
                p.tube([(0.2, 0, H), (-1.0, 0.4, 0.3), (-1.2, 0.5, 0.0)], 0.015, mat="rattan" if g == "Ocean" else "rope", segs=3)
                p.cyl(0.05, 0.04, 0.5, T((-1.2, 0.5, 0)), mat="wood", segs=5)
        power(p, -W * 0.3, D * 0.4, 0.9, muscle)
    else:  # load and region marks
        x = 0 if g == "Radiant" else tip[0]
        if t == "hand":
            sack(p, x, -0.2, 0.2, 0.35, mat="cloth") if g != "Ocean" else p.box((0.5, 0.4, 0.3), T((x, -0.2, 0.15)), mat="rattan", bevel=0)
        else:
            p.box((0.6, 0.5, 0.4), T((x, -0.2, 0.2)), mat="metal", bevel=0)
        if g == "Ocean":
            horn(p, tip[0], tip[1], tip[2], 0.3, 1, mat="accent")
        elif g == "Radiant":
            dome(p, 0.2, H * 0.92 + 0.07, mat="fit", segs=8)
        elif g == "Gale":
            pegs(p, 0.12, H * 0.4, 4, 0.25)


# ================================================================ PrintingPress


def printing_press(p, slot):
    e, g = p.era, p.region
    W, D, H = frame(p, PRINT)
    t = tier(e)
    if t == "hand" and g != "Metropolis":
        Z = 0.05 if g == "Gale" else 0.75
        if slot == "base":
            if g == "Gale":  # cloth pegged out on the ground
                p.box((W * 1.4, D * 1.4, 0.01), T((0, 0, 0.005)), mat="cloth", bevel=0)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        p.cyl(0.015, 0.01, 0.12, T((sx * W * 0.7, sy * D * 0.7, 0)), mat="wood", segs=4, bevel=0)
            else:  # low stamping table
                p.box((W * 1.3, D, 0.06), T((0, 0, Z - 0.03)), mat="body", bevel=0)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        post(p, sx * W * 0.6, sy * D * 0.42, Z - 0.06, 0.03)
        elif slot == "mechanism":  # printed cloth with a stamped pattern
            p.box((W * 0.9, D * 0.8, 0.005), T((0, 0, Z + 0.003)), mat="cloth", bevel=0)
            for i in range(4):
                for j in range(3):
                    x, y = -W * 0.3 + i * W * 0.2, -D * 0.25 + j * D * 0.25
                    p.box((0.06, 0.06, 0.003), M(loc=(x, y, Z + 0.007), rot=(0, 0, 45)), mat="accent", bevel=0)
        elif slot == "drive":  # the stamp in use
            x = W * 0.25
            if g == "Gale":  # calabash stamp with a stick handle
                p.lathe([(0.06, 0), (0.05, 0.03), (0.0, 0.05)], T((x, 0, Z + 0.01)), mat="gourd", segs=6)
                rod(p, (x, 0, Z + 0.04), (x, 0, Z + 0.2), 0.01, mat="wood", segs=4)
            else:
                p.box((0.12, 0.12, 0.05), T((x, 0, Z + 0.035)), mat="wood_dark" if g == "Radiant" else "metal", bevel=0)
                p.cyl(0.02, 0.02, 0.08, T((x, 0, Z + 0.06)), mat="wood", segs=5)
        elif slot == "power":  # dye pot or wax pan over a small fire
            x, y = -W * 0.75, -D * 0.4
            if g == "Ocean":
                fire(p, x, y, 0.0, 0.08, n=2)
                p.lathe([(0, 0.12), (0.15, 0.13), (0.17, 0.22)], T((x, y, 0)), mat="metal", segs=8)
                for s in (-1, 1):
                    p.cyl(0.015, 0.015, 0.14, T((x + s * 0.12, y, 0)), mat="stone", segs=4, bevel=0)
            else:
                p.lathe([(0, 0), (0.18, 0.02), (0.2, 0.25), (0.15, 0.3)], T((x, y, 0)), mat="clay" if g == "Gale" else "brass", segs=8)
                p.cyl(0.16, 0.16, 0.01, T((x, y, 0.27)), mat="accent", segs=8, bevel=0)
        else:
            if g == "Ocean":
                for sx in (-1, 1):
                    horn(p, sx * W * 0.65, 0, Z, 0.12, sx, mat="accent")
            elif g == "Gale":
                for i in range(3):
                    p.lathe([(0.05, 0), (0.04, 0.03), (0, 0.04)], T((-W * 0.4 + i * 0.12, D * 0.85, 0)), mat="gourd", segs=6)
                zig(p, 0.2, 0.0, 0.03, 6, T((W * 0.85, D * 0.6, 0)))
            else:
                for i in range(3):
                    p.box((0.1, 0.1, 0.05), T((-W * 0.45 + i * 0.13, D * 0.3, Z + 0.025)), mat="wood_dark", bevel=0)
                petals(p, 0.1, Z, 6, 0.04, T((W * 0.5, D * 0.3, 0)), tilt=80)
        return
    # platen press: region frame, rollers and a crank or engine
    Zb = 0.75
    if slot == "base":
        for sx in (-1, 1):
            p.box((0.1, D * 0.8, H), T((sx * W * 0.45, 0, H / 2)), mat="body", bevel=0)
        p.box((W, D * 0.8, 0.08), T((0, 0, H)), mat="body", bevel=0)
        p.box((W * 0.9, D, 0.06), T((0, 0, Zb)), mat="body", bevel=0)
    elif slot == "mechanism":
        if t == "hand":  # platen and screw
            p.box((W * 0.6, D * 0.6, 0.06), T((0, 0, Zb + 0.25)), mat="wood_dark", bevel=0)
            p.cyl(0.04, 0.04, H - Zb - 0.3, T((0, 0, Zb + 0.3)), mat="wood", segs=8)
        else:
            for k in range(2):
                xcyl(p, 0.12, W * 0.8, (0, -D * 0.2 + k * 0.28, Zb + 0.25), mat="metal", segs=10)
    elif slot == "drive":
        if t == "hand":
            rod(p, (-0.4, 0, H * 0.85), (0.4, 0, H * 0.85), 0.02, mat="wood", segs=5)
        else:
            xwheel(p, 0.3, (W * 0.5 + 0.05, 0, Zb + 0.25), rim="metal", hub="fit", spokes=5, t=0.03)
    elif slot == "power":
        power(p, -W * 0.75, 0, 0.6, lambda: papers(p, -W * 0.3, -D * 0.25, Zb + 0.04, 0.3, 0.2, n=4))
    else:
        papers(p, W * 0.25, -D * 0.3, Zb + 0.04, 0.25, 0.18, n=3)
        mark_region(p, 0, -D * 0.4, H, 0.04)
        if g == "Ocean":
            for sx in (-1, 1):
                horn(p, sx * W * 0.5, 0, H + 0.08, 0.15, sx, mat="accent")
        elif g == "Radiant":
            dome(p, 0.12, H + 0.08, mat="fit", segs=8)


# ================================================================ Generator


def generator(p, slot):
    e, g = p.era, p.region
    W, D, H = frame(p, GEN)
    t = tier(e)
    if t == "hand":
        if g in ("Ocean", "Metropolis"):  # undershot water wheel at a race
            R = 0.9
            c = (0, 0, R)
            if slot == "base":
                for sy in (-1, 1):
                    beam(p, (0, sy * 0.35, 0), (0, sy * 0.35, R + 0.1), 0.1, mat="bamboo" if g == "Ocean" else "wood", bevel=0)
                p.box((0.5, 2.4, 0.15), T((0, 0, 0.075)), mat="stone", bevel=0)
            elif slot == "mechanism":
                xwheel(p, R, c, rim="bamboo" if g == "Ocean" else "wood", hub="wood_dark", spokes=8, t=0.05)
            elif slot == "drive":
                for i in range(10):
                    a = i * TAU / 10
                    p.box((0.4, 0.02, 0.22), M(loc=(0, math.cos(a) * R, R + math.sin(a) * R), rot=(math.degrees(a), 0, 0)), mat="rattan" if g == "Ocean" else "wood", bevel=0)
            elif slot == "power":
                xcyl(p, 0.05, 1.0, (0.5, 0, R), mat="wood", segs=6)
                p.box((0.4, 0.4, 0.5), T((1.0, 0, R - 0.25)), mat="wood_dark", bevel=0)  # the turned load: a stamp house
            else:
                if g == "Ocean":
                    for s in (-1, 1):
                        horn(p, 0, s * 0.35, R + 0.1, 0.18, s, mat="accent")
                else:
                    bucket(p, 0.6, -0.8, 0.15, 0.3)
            return
        if g == "Gale":  # clay fire hearth ringed with pegs
            if slot == "base":
                p.lathe([(0.55, 0), (0.55, 0.25), (0.4, 0.3), (0.4, 0.05)], mat="clay", segs=10)
            elif slot == "mechanism":
                fire(p, 0, 0, 0.1, 0.15, n=3)
            elif slot == "drive":
                logs(p, 0, 0, 0.12, 0.6, 0.04, n=4)
            elif slot == "power":
                for i in range(3):
                    a = i * TAU / 3
                    rod(p, (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.25), (0, 0, 0.9), 0.025, mat="wood", segs=4)
                p.lathe([(0, 0.55), (0.18, 0.6), (0.2, 0.75)], mat="clay", segs=8)
            else:
                pegs(p, 0.5, 0.15, 8, 0.2)
                zig(p, 0.56, 0.12, 0.1, 12)
            return
        # Radiant: sweep mill under a domed post
        if slot == "base":
            flagstone(p, W * 0.8, D * 0.8, 0.04, 0, mat="sandstone", rough=0.1)
        elif slot == "mechanism":
            p.cyl(0.6, 0.6, 0.15, T((0, 0, 0.5)), mat="wood", segs=12)
            for i in range(12):
                a = i * TAU / 12
                p.box((0.06, 0.04, 0.06), T((math.cos(a) * 0.62, math.sin(a) * 0.62, 0.65)), mat="wood_dark", bevel=0)
        elif slot == "drive":
            beam(p, (0, 0, 0.7), (W * 0.45, -0.2, 0.75), 0.08, mat="wood", bevel=0)
        elif slot == "power":
            post(p, 0, 0, H, 0.1)
        else:
            dome(p, 0.3, H, mat="fit", segs=8)
            petals(p, 0.62, 0.48, 8, 0.06, tilt=70)
        return
    # machine and high tiers: stator housing in the region's shape beside the engine
    x0 = -W * 0.2
    if slot == "base":
        p.box((W, D, 0.12), T((0, 0, 0.06)), mat="stone" if t == "machine" else "fit", bevel=0)
    elif slot == "mechanism":
        R = D * 0.38
        if g == "Ocean":
            ycyl(p, R, D * 0.7, (x0, 0, 0.12 + R), mat="body", segs=10)
            p.plate([(-R * 1.3, 0), (-R * 1.4, R * 0.25), (0, R * 0.6), (R * 1.4, R * 0.25), (R * 1.3, 0)], D * 0.75, T((x0, 0, 0.12 + R * 1.9)), mat="fit", bevel=0)
        elif g == "Gale":
            p.ball(1.0, M(loc=(x0, 0, 0.12 + R), scale=(R, R * 1.1, R)), mat="body", segs=(10, 6))
        elif g == "Radiant":
            p.lathe([(R * 0.8, 0.12), (R, 0.12 + R * 0.4), (R, 0.12 + R * 1.5), (R * 0.7, 0.12 + R * 1.8)], T((x0, 0, 0)), mat="body", segs=10)
            dome(p, R * 0.7, 0.12 + R * 1.8, T((x0, 0, 0)), mat="fit", segs=8)
        else:
            if e == "Industrial":
                steps(p, R * 2.2, D * 0.7, 0.12, 3, R * 0.6, T((x0, 0, 0)), mat="body", shrink=0.85)
            else:
                ycyl(p, R, D * 0.7, (x0, 0, 0.12 + R), mat="body", segs=12)
                if t == "high":
                    fins(p, R, 0.12, 0.12 + R * 2, 6, T((x0, 0, 0)))
    elif slot == "drive":  # shaft and belt to the engine
        xcyl(p, 0.04, W * 0.5, (0.05, 0, 0.12 + D * 0.38), mat="metal", segs=6)
    elif slot == "power":
        engine(p, W * 0.32, 0, 0.12, 0.7)
    else:  # cables to a switch board
        p.tube([(x0, -D * 0.3, 0.2), (x0 - 0.2, -D * 0.6, 0.1), (x0 - 0.5, -D * 0.6, 0.0)], 0.02, mat="rubber", segs=4)
        p.box((0.25, 0.08, 0.4), T((x0 - 0.5, -D * 0.6, 0.5)), mat="body", bevel=0)
        p.cyl(0.03, 0.03, 0.02, T((x0 - 0.5, -D * 0.6 - 0.05, 0.55)) @ M(rot=(90, 0, 0)), mat="glow" if e in ("Steampunk", "Future", "Wasteland", "Ancient") else "glass", segs=6, bevel=0)
        mark_region(p, x0, 0, 0.12, 0.05)


# ================================================================ SewingMachine


def sewing_machine(p, slot):
    e, g = p.era, p.region
    W, D, H = frame(p, SEW)
    t = tier(e)
    Z = max(H, 0.72)
    if t == "hand" and g != "Metropolis":
        if g == "Ocean":  # mat-sewing frame: two bamboo stakes, a pandanus mat strung between
            if slot == "base":
                for sx in (-1, 1):
                    post(p, sx * W * 0.5, 0, 1.0, 0.03)
            elif slot == "mechanism":
                p.box((W * 0.9, 0.01, 0.6), T((0, 0, 0.6)), mat="rattan", bevel=0)
            elif slot == "drive":
                for sx in (-1, 1):
                    p.tube([(sx * W * 0.45, 0, 0.9), (sx * W * 0.5, 0, 0.95)], 0.005, mat="rope", segs=3)
            elif slot == "power":
                rod(p, (W * 0.1, -0.02, 0.5), (W * 0.2, -0.1, 0.45), 0.004, mat="bone", segs=3)  # bone needle
            else:
                for sx in (-1, 1):
                    horn(p, sx * W * 0.5, 0, 1.0, 0.1, sx, mat="accent")
            return
        if g == "Gale":  # leather lacing frame pegged out on stakes
            if slot == "base":
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        p.cyl(0.02, 0.015, 0.9, T((sx * W * 0.45, sy * 0.15, 0)), mat="wood", segs=4)
            elif slot == "mechanism":
                p.box((W * 0.75, 0.01, 0.55), T((0, 0, 0.55)), mat="hide", bevel=0)
            elif slot == "drive":
                for i in range(6):
                    z = 0.3 + i * 0.1
                    for sx in (-1, 1):
                        p.tube([(sx * W * 0.37, 0, z), (sx * W * 0.45, 0, z + 0.03)], 0.004, mat="leather", segs=3)
            elif slot == "power":
                rod(p, (0.1, -0.03, 0.6), (0.2, -0.12, 0.5), 0.006, mat="wood", segs=3)  # awl
            else:
                pegs(p, 0.02, 0.85, 4, 0.08, T((-W * 0.45, -0.15, 0)))
                zig(p, W * 0.2, 0.7, 0.05, 6, M(scale=(1, 0.1, 1)))
            return
        # Radiant embroidery frame on low legs
        Zf = 0.4
        if slot == "base":
            for sx in (-1, 1):
                for sy in (-1, 1):
                    p.cyl(0.03, 0.03, Zf, T((sx * W * 0.45, sy * D * 0.4, 0)), mat="wood_dark", segs=6)
        elif slot == "mechanism":
            p.box((W * 0.85, D * 0.75, 0.005), T((0, 0, Zf + 0.01)), mat="cloth", bevel=0)
            for i in range(6):
                p.box((0.04, 0.04, 0.004), M(loc=(-W * 0.3 + i * W * 0.12, 0, Zf + 0.015), rot=(0, 0, 45)), mat="accent", bevel=0)
        elif slot == "drive":
            for sy in (-1, 1):
                xcyl(p, 0.025, W, (0, sy * D * 0.4, Zf + 0.01), mat="wood", segs=6)
        elif slot == "power":
            p.tube([(0.1, -0.1, Zf + 0.02), (0.15, -0.15, Zf + 0.12)], 0.002, mat="metal", segs=3)
        else:
            petals(p, 0.06, Zf, 6, 0.03, T((W * 0.45, D * 0.4, 0)), tilt=80)
            p.lathe([(0, 0), (0.08, 0.01), (0.1, 0.06)], T((-W * 0.6, -D * 0.3, 0)), mat="brass", segs=8)
        return
    # sewing table with a machine head shaped by the region; treadle (hand), engine (later)
    if slot == "base":
        p.box((W, D, 0.04), T((0, 0, Z - 0.02)), mat="body" if t != "machine" or g != "Metropolis" else "wood", bevel=0)
        for sx in (-1, 1):
            p.box((0.05, D * 0.8, Z - 0.04), T((sx * W * 0.45, 0, (Z - 0.04) / 2)), mat="metal" if t != "hand" else "wood_dark", bevel=0)
    elif slot == "mechanism":  # machine head
        x, z = W * 0.05, Z
        if g == "Ocean":
            p.box((0.35, 0.12, 0.08), T((x, 0, z + 0.04)), mat="fit", bevel=0)
            p.box((0.08, 0.12, 0.25), T((x + 0.14, 0, z + 0.2)), mat="fit", bevel=0)
            p.plate([(-0.22, 0), (-0.24, 0.03), (0, 0.08), (0.24, 0.03), (0.22, 0)], 0.13, T((x, 0, z + 0.3)), mat="fit", bevel=0)
        elif g == "Gale":
            p.ball(1.0, M(loc=(x + 0.05, 0, z + 0.2), scale=(0.2, 0.08, 0.14)), mat="fit", segs=(8, 5))
        elif g == "Radiant":
            p.box((0.35, 0.12, 0.25), T((x, 0, z + 0.125)), mat="fit", bevel=0.2)
            dome(p, 0.06, z + 0.25, T((x + 0.1, 0, 0)), mat="accent", segs=6)
        else:
            if e == "Industrial":
                steps(p, 0.4, 0.12, z, 3, 0.08, T((x, 0, 0)), mat="fit", shrink=0.8)
            else:
                p.box((0.38, 0.12, 0.08), T((x, 0, z + 0.04)), mat="fit", bevel=0.1)
                p.box((0.08, 0.12, 0.28), T((x + 0.15, 0, z + 0.2)), mat="fit", bevel=0.1)
                p.box((0.38, 0.1, 0.07), T((x, 0, z + 0.3)), mat="fit", bevel=0.1)
        p.cyl(0.004, 0.004, 0.1, T((x - 0.12, 0, z)), mat="metal", segs=3, bevel=0)
    elif slot == "drive":  # hand wheel
        xwheel(p, 0.09, (W * 0.05 + 0.24, 0, Z + 0.22), rim="metal", hub="metal", spokes=4, t=0.015)
    elif slot == "power":
        def treadle():
            p.box((W * 0.4, 0.25, 0.03), M(loc=(0, 0.0, 0.1), rot=(10, 0, 0)), mat="metal", bevel=0)
            xwheel(p, 0.25, (W * 0.35, 0, 0.35), rim="metal", hub="metal", spokes=6, t=0.02)
        if t == "hand":
            treadle()
        else:
            engine(p, W * 0.32, D * 0.1, 0.08, 0.4)
    else:
        p.box((0.3, 0.2, 0.004), T((-W * 0.25, -D * 0.1, Z + 0.002)), mat="cloth", bevel=0)
        p.cyl(0.02, 0.02, 0.05, T((W * 0.3, -D * 0.3, Z)), mat="accent", segs=6, bevel=0)
        mark_region(p, -W * 0.45, -D * 0.4, Z * 0.5, 0.03)


# ================================================================ Drill


def drill(p, slot):
    e, g = p.era, p.region
    W, D, H = frame(p, DRILL)
    t = tier(e)
    if t == "hand":  # small hand drills on a block or low bench
        Zb = 0.06 if g in ("Ocean", "Gale") else 0.45
        if slot == "base":
            if Zb < 0.1:
                p.box((0.45, 0.25, Zb), T((0, 0, Zb / 2)), mat="body" if g == "Ocean" else "wood", bevel=0.05)
            else:
                p.box((0.6, 0.35, 0.05), T((0, 0, Zb - 0.025)), mat="body", bevel=0)
                for sx in (-1, 1):
                    p.box((0.05, 0.3, Zb - 0.05), T((sx * 0.25, 0, (Zb - 0.05) / 2)), mat="body", bevel=0)
        elif slot == "mechanism":  # the spindle and bit
            p.cyl(0.012, 0.01, 0.4, T((0, 0, Zb)), mat="wood", segs=5)
            p.cyl(0.004, 0.0, 0.03, T((0, 0, Zb - 0.005)), mat="metal", segs=4, bevel=0)
        elif slot == "drive":
            if g == "Ocean":  # pump drill: crossbar and flywheel
                rod(p, (-0.18, 0, Zb + 0.25), (0.18, 0, Zb + 0.25), 0.012, mat="bamboo", segs=4)
                p.cyl(0.08, 0.08, 0.03, T((0, 0, Zb + 0.08)), mat="stone", segs=10)
                for s in (-1, 1):
                    p.tube([(s * 0.18, 0, Zb + 0.25), (0, 0, Zb + 0.4)], 0.003, mat="rattan", segs=3)
            elif g == "Gale":  # bow and string
                p.tube([(-0.25, -0.15, Zb + 0.2), (0, -0.2, Zb + 0.22), (0.25, -0.15, Zb + 0.2)], 0.01, mat="wood", segs=4)
                p.tube([(-0.25, -0.15, Zb + 0.2), (0, 0, Zb + 0.2), (0.25, -0.15, Zb + 0.2)], 0.002, mat="leather", segs=3)
            elif g == "Radiant":  # strap drill: a cord pulled back and forth
                p.tube([(-0.25, -0.1, Zb + 0.2), (0, 0, Zb + 0.2), (0.25, -0.1, Zb + 0.2)], 0.003, mat="rope", segs=3)
                for s in (-1, 1):
                    rod(p, (s * 0.25, -0.1, Zb + 0.18), (s * 0.25, -0.1, Zb + 0.25), 0.012, mat="wood_dark", segs=4)
            else:  # brace crank
                p.tube([(0, 0, Zb + 0.25), (0.1, 0, Zb + 0.28), (0.1, 0, Zb + 0.36), (0, 0, Zb + 0.4)], 0.008, mat="metal", segs=4)
        elif slot == "power":  # the cap block pressed from above
            p.cyl(0.04, 0.035, 0.05, T((0, 0, Zb + 0.4)), mat="stone" if g in ("Ocean", "Gale") else "wood_dark", segs=6)
        else:
            if g == "Ocean":
                horn(p, 0.22, 0, Zb, 0.06, 1, mat="accent")
            elif g == "Gale":
                for i in range(4):
                    p.ball(0.012, T((0.15 + i * 0.03, 0.08, Zb + 0.01)), mat="bone", segs=(4, 3))
                zig(p, 0.06, Zb * 0.5, Zb * 0.8, 6, T((-0.15, 0, 0)))
            elif g == "Radiant":
                for i in range(5):
                    p.ball(0.008, T((0.15 + i * 0.022, 0.1, Zb + 0.008)), mat="accent", segs=(4, 3))
                petals(p, 0.04, Zb, 5, 0.02, T((-0.2, 0.1, 0)), tilt=80)
            else:
                p.box((0.15, 0.1, 0.03), T((-0.18, 0.08, Zb + 0.015)), mat="wood", bevel=0)
        return
    # machine and high tiers: a rig tower in the region's frame, bit at the foot, engine beside
    Ht = max(H, 1.8)
    if slot == "base":
        if g == "Ocean":
            for s in (-1, 1):
                rod(p, (s * 0.6, 0, 0), (0, 0, Ht), 0.05, mat="body", segs=5)
            rod(p, (0, 0.6, 0), (0, 0, Ht), 0.05, mat="body", segs=5)
        elif g == "Gale":
            p.lathe([(0.45, 0), (0.35, Ht * 0.3), (0.12, Ht)], mat="body", segs=6)
        elif g == "Radiant":
            for sx in (-1, 1):
                beam(p, (sx * 0.45, 0, 0), (sx * 0.45, 0, Ht), 0.1, mat="body", bevel=0)
            beam(p, (-0.55, 0, Ht), (0.55, 0, Ht), 0.12, mat="body", bevel=0)
        elif e == "Industrial":
            steps(p, 0.9, 0.9, 0, 5, Ht / 5, mat="body", shrink=0.8)
        else:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rod(p, (sx * 0.5, sy * 0.5, 0), (sx * 0.1, sy * 0.1, Ht), 0.04, mat="metal", segs=4)
    elif slot == "mechanism":  # drill string and bit
        p.cyl(0.04, 0.04, Ht * 0.85, T((0, -0.25 if g == "Gale" else 0, 0.05)), mat="metal", segs=6)
        p.cyl(0.08, 0.0, 0.15, T((0, -0.25 if g == "Gale" else 0, -0.02)) @ M(rot=(180, 0, 0)) @ T((0, 0, -0.15)), mat="metal", segs=6, bevel=0)
    elif slot == "drive":  # crown pulley and cable
        xwheel(p, 0.15, (0, 0, Ht - 0.1), rim="metal", hub="fit", spokes=4, t=0.02)
        p.tube([(0, -0.15, Ht - 0.1), (W * 0.4, -0.1, 0.6)], 0.01, mat="metal", segs=3)
    elif slot == "power":
        engine(p, W * 0.5, 0.3, 0, 0.6)
    else:
        p.box((0.5, 0.5, 0.05), T((0, -0.1, 0.025)), mat="stone", bevel=0)
        mark_region(p, 0, 0, Ht * 0.6, 0.05)
        if g == "Ocean":
            lash(p, 0.08, Ht - 0.15, 0.1, segs=6)
        elif g == "Radiant":
            dome(p, 0.15, Ht + 0.06, mat="fit", segs=8)


for _g in REGIONS:
    regional("Press", _g)(press)
    regional("WindPump", _g)(wind_pump)
    regional("Crane", _g)(crane)
    regional("PrintingPress", _g)(printing_press)
    regional("Generator", _g)(generator)
    regional("SewingMachine", _g)(sewing_machine)
    regional("Drill", _g)(drill)
