"""Four-planet forms of the music, science and play shells (cosmos_chimera everyday-objects.md#四星球形體, Q-A38 batch 4,
instruments).

Spectacles, Scale, Microscope, Lute, Drum, Keyboard, MusicBox and BoardGame for Ocean, Gale, Radiant and Metropolis
in all 8 eras. Slots and frames are forms_instrument.py's (shell / panel / controls / core / attachment; everything
stands on z = 0 facing -Y; Microscope and Keyboard are floor-standing scene pieces, the rest are carried; the lute
stands on its tail, spectacles stand on their rims with the temples folded back +Y).
Glow: the 3C rule (forms_region_device.lamp): only Steampunk, Future, Wasteland and Ancient draw small glow accents,
music and play pieces never light more than that.

Each region keeps one silhouette and swaps the mechanism by tier (hand-made: gut, hide, pebbles, struck bars; machine:
steel strings, lugs, chains, dials, cranks; high-tech: light strings and floating parts):
- Ocean: sape boat lute with a curled head, kendang barrel drum on feet, gender bars over bamboo resonators in a
  horned teak frame, angklung rattle frame, congkak boat board, coconut-shell pans on a bamboo steelyard, bamboo
  slit shades.
- Gale: kora with a big gourd and hand posts, djembe goblet with a peg ring, balafon with gourd resonators, mbira on
  a gourd, oware board on a carved pedestal, gourd pans on a forked post, hide slit goggles.
- Radiant: sitar with two gourds and frets, tabla pair (wooden dayan, brass bayan), jal tarang bowls / harmonium,
  shruti box, chaupar cross board with cowries and cones, brass tula balance under a dome, lorgnette.
- Metropolis by era: wire pince-nez, deco steps, Stroh horn violin, chrome snare, brass pipes, scrap, chrome fins.
"""
import math

from mathutils import Matrix

from forms_instrument import blk, lens, rim, strings
from forms_region_device import badge, housing, lamp, mark, pick, tier
from forms_region_pilot import dome, fins, gear, horn, lash, pegs, petals, steps, zig
from forms_tools import disk, rod
from kit_forms import F, J, regional
from kit_lib import M, REGIONS

T = Matrix.Translation
TAU = math.tau


def string_mat(p):
    t = tier(p.era)
    return "rope" if t == "hand" else "steel" if t == "machine" else lamp(p, "steel")


# ================================================================ Spectacles (carried, on the rims)


def spectacles(p, slot):
    e, g = p.era, p.region
    r, gap = F(p, 0.022, 0.1), F(p, 0.016, 0.15)
    z = r * 1.1
    xs = (-(r + gap / 2), r + gap / 2)
    arm = F(p, 0.12, 0.08)
    W = (r + gap / 2) * 2 + r * 1.6
    t = tier(e)
    if t == "hand" and g in ("Ocean", "Gale"):  # slit shades: one band with two slits
        if slot == "shell":
            if g == "Ocean":  # bamboo strip bent round the brow, ends upswept
                p.plate([(-W / 2, z - r * 0.6), (W / 2, z - r * 0.6), (W / 2 * 1.05, z + r * 0.9), (-W / 2 * 1.05, z + r * 0.9)], 0.005, mat="body", bevel=0)
            else:  # hide band, pointed over the nose
                p.plate([(-W / 2, z - r * 0.8), (W / 2, z - r * 0.8), (W / 2, z + r * 0.7), (0, z + r * 1.2), (-W / 2, z + r * 0.7)], 0.006, mat="hide", bevel=0)
        elif slot == "panel":
            for x in xs:
                p.box((r * 1.5, 0.008, r * J(p, 0.22, 0.3)), T((x, 0, z)), mat="rubber", bevel=0)
        elif slot == "controls":
            p.box((gap * 0.7, 0.008, r * 0.5), T((0, 0, z - r * 0.55)), mat="fit", bevel=0)
        elif slot == "core":
            if g == "Ocean":
                for s in (-1, 1):
                    horn(p, s * W / 2, -0.004, z + r * 0.6, r * 0.9, s, mat="accent")
            else:
                for i in range(5):
                    p.ball(r * 0.13, T(((i - 2) * r * 0.45, -0.005, z + r * 0.55)), mat=("accent", "bone")[i % 2], segs=(4, 3))
        else:
            for s in (-1, 1):
                p.tube([(s * W / 2, 0, z), (s * W / 2, arm * 0.5, z + 0.004), (s * W * 0.4, arm, z + J(p, 0.01, 0.5))], 0.0025,
                       mat="rattan" if g == "Ocean" else "leather", segs=3)
        return
    if t == "high":  # visor band in the region's outline
        if slot == "shell":
            if g == "Ocean":
                p.plate([(-W / 2, z + r * 0.6), (W / 2, z + r * 0.6), (W / 2 * 1.1, z + r * 1.3), (0, z + r * 1.0), (-W / 2 * 1.1, z + r * 1.3)], 0.006, mat="body", bevel=0)
            elif g == "Radiant":
                p.box((W, 0.006, r * 0.4), T((0, 0, z + r * 0.85)), mat="body", bevel=0.3)
                dome(p, r * 0.25, z + r * 1.05, T((0, -0.004, 0)), mat="fit", segs=6)
            else:
                p.box((W, 0.006, r * 0.4), T((0, 0, z + r * 0.85)), mat="body", bevel=0.3)
        elif slot == "panel":
            p.box((W * 0.95, 0.004, r * 1.5), T((0, -0.003, z)), mat="glass", bevel=0)
        elif slot == "controls":
            p.box((gap * 0.8, 0.008, r * 0.4), T((0, 0.002, z - r * 0.6)), mat="fit", bevel=0)
        elif slot == "core":
            p.box((W * J(p, 0.5, 0.3), 0.002, r * 0.12), T((0, -0.006, z + r * 0.4)), mat=lamp(p), bevel=0)
        else:
            for s in (-1, 1):
                p.box((0.005, arm, r * 0.35), T((s * W / 2, arm / 2, z + r * 0.8)), mat="body", bevel=0)
                if g == "Gale":
                    pegs(p, 0.004, z + r * 0.8, 3, r * 0.5, T((s * W / 2, arm * 0.2, 0)))
                elif g == "Metropolis":
                    fins(p, 0.004, z + r * 0.5, z + r * 1.1, 2, T((s * W / 2, arm * 0.3, 0)))
        return
    # round rims: Radiant / Metropolis hand-made lorgnette and pince-nez, every region's machine goggles
    goggle = t == "machine"
    rmat = pick(p, "brass" if g == "Radiant" else "iron", "fit")
    if slot == "shell":
        for x in xs:
            if goggle:
                if g == "Metropolis" and e == "Industrial":
                    p.box((r * 2, r * 0.6, r * 1.6), T((x, r * 0.3, z)), mat="body", bevel=0)
                else:
                    p.cyl(r * 1.05, r * 1.0, r * 0.7, T((x, 0, z)) @ M(rot=(90, 0, 0)), mat="body" if g != "Gale" else "leather", segs=10)
            else:
                rim(p, x, z, r, r * 0.08, rmat, segs=10 if g == "Radiant" else 8)
    elif slot == "panel":
        for x in xs:
            lens(p, x, z, r * 0.9, mat=lamp(p, "glass") if goggle else "glass", y=-r * (0.7 if goggle else 0))
    elif slot == "controls":
        p.tube([(xs[0] + r, 0, z + r * 0.2), (0, 0, z + r * J(p, 0.55, 0.2)), (xs[1] - r, 0, z + r * 0.2)], r * 0.07, mat=rmat, segs=4)
    elif slot == "core":  # the region's mark on the rims
        if g == "Ocean":
            lash(p, r * 1.05, 0, r * 0.5, T((xs[0], -r * 0.35, z)) @ M(rot=(90, 0, 0)), segs=6)
        elif g == "Gale":
            zig(p, r * 1.05, 0, r * 0.4, 6, T((xs[1], -r * 0.35, z)) @ M(rot=(90, 0, 0)))
        elif g == "Radiant":
            petals(p, r * 0.15, 0, 4, r * 0.25, T((0, -0.003, z + r * 0.7)) @ M(rot=(90, 0, 0)), tilt=0)
        elif e == "Steampunk":
            gear(p, r * 0.4, T((xs[1] + r * 0.9, -r * 0.4, z + r * 0.7)) @ M(rot=(90, 0, 0)))
        else:
            for x in xs:
                p.ball(r * 0.1, T((x + math.copysign(r, x), 0, z + r * 0.3)), mat="metal", segs=(4, 3))
    else:
        if goggle:  # strap
            p.tube([(xs[0] - r, 0, z), (xs[0] - r * 1.5, arm * 0.7, z), (0, arm * J(p, 1.2, 0.1), z), (xs[1] + r * 1.5, arm * 0.7, z), (xs[1] + r, 0, z)],
                   r * 0.12, mat="grip", segs=3)
        elif g == "Radiant":  # lorgnette handle swept up from the left rim
            rod(p, (xs[0] - r, 0, z), (xs[0] - r * 2.2, 0.0, z + arm * J(p, 0.6, 0.1)), 0.003, 0.002, mat="accent", segs=4)
        else:  # pince-nez chain
            p.tube([(xs[1] + r, 0, z), (xs[1] + r * 1.6, 0.01, z * 0.4), (xs[1] + r * J(p, 2.4, 0.1), 0.03, 0.003)], 0.0012, mat="metal", segs=3)


# ================================================================ Scale (carried beam balance)


def scale(p, slot):
    e, g = p.era, p.region
    H, Wb = F(p, 0.32, 0.08), F(p, 0.34, 0.08)
    t = tier(e)
    off = Wb * 0.15 if g == "Ocean" else 0.0  # Ocean dacing: off-centre pivot, one pan
    armw = Wb * (0.6 if g == "Ocean" else 1.0)
    sides = (-1,) if g == "Ocean" else (-1, 1)
    if slot == "shell":  # base and post
        if g == "Ocean":
            blk(p, 0, 0, 0, 0.12, 0.08, 0.02, mat="body")
            p.cyl(0.01, 0.009, H, T((0, 0, 0.02)), mat=pick(p, "bamboo", "metal", "body"), segs=6)
            for k in (0.35, 0.7):
                p.ring(0.011, 0.002, T((0, 0, H * k)), mat="fit", segs=6)
        elif g == "Gale":  # forked post on a gourd foot
            p.ball(1.0, M(loc=(0, 0, 0.025), scale=(0.06, 0.06, 0.03)), mat=pick(p, "gourd", "body"), segs=(8, 4))
            p.cyl(0.009, 0.008, H * 0.8, T((0, 0, 0.04)), mat=pick(p, "wood", "metal", "body"), segs=5)
            for s in (-1, 1):
                rod(p, (0, 0, H * 0.82), (s * 0.02, 0, H + 0.005), 0.006, 0.005, mat=pick(p, "wood", "metal", "body"), segs=4)
        elif g == "Radiant":  # turned brass column
            p.lathe([(0, 0), (0.06, 0), (0.06, 0.015), (0.02, 0.03), (0.012, H * 0.5), (0.018, H * 0.55), (0.011, H), (0, H)], mat=pick(p, "brass", "body"), segs=8)
        else:
            if e == "Industrial":
                steps(p, 0.12, 0.1, 0, 3, 0.012, mat="body", shrink=0.75)
                p.cyl(0.01, 0.01, H - 0.036, T((0, 0, 0.036)), mat="metal", segs=6)
            else:
                p.lathe([(0, 0), (0.055, 0), (0.05, 0.02), (0.012, 0.03), (0.01, H), (0, H)], mat="body", segs=8 if t != "high" else 10)
    elif slot == "panel":  # pointer or dial at the pivot
        if t == "machine":
            disk(p, (off, -0.012, H - 0.03), J(p, 0.025, 0.1), 0.006, "y", "fit", segs=10)
            disk(p, (off, -0.016, H - 0.03), 0.02, 0.002, "y", lamp(p, "bone"), segs=10)
        elif t == "high":
            p.box((0.04, 0.003, 0.015), T((off, -0.012, H - 0.02)), mat=lamp(p), bevel=0)
        else:
            p.plate([(-0.01, H + 0.008), (0.01, H + 0.008), (0, H + J(p, 0.05, 0.2))], 0.004, T((off, -0.006, 0)), mat="accent", bevel=0)
    elif slot == "controls":  # beam
        x0, x1 = -armw / 2 + off, armw / 2 + off
        rod(p, (x0, 0, H), (x1, 0, H), 0.005, mat=pick(p, "bamboo" if g == "Ocean" else "wood_dark", "metal", "body"), segs=5)
        if g == "Ocean":
            horn(p, x1, 0, H, 0.03, 1, mat="accent")
        elif g == "Radiant":
            for x, s in ((x0, -1), (x1, 1)):
                horn(p, x, 0, H, 0.025, s, mat="fit")  # peacock-curl beam ends
    elif slot == "core":  # weights
        if g == "Ocean":  # sliding poise on the long arm
            x = -armw / 2 + off + armw * J(p, 0.25, 0.3)
            p.tube([(x, 0, H), (x, 0, H - 0.05)], 0.001, mat="fit", segs=3)
            p.lathe([(0, 0), (0.014, 0.005), (0.016, 0.02), (0.006, 0.03)], T((x, 0, H - 0.08)), mat=pick(p, "stone", "metal", "body"), segs=6)
        elif t == "hand":
            for i in range(3):
                p.ball(0.01 - i * 0.002, M(loc=(0.07 + i * 0.022, -0.05, 0.008), scale=(1.2, 1, 0.7)), mat="stone" if g != "Radiant" else "accent", segs=(5, 3))
        elif t == "machine":
            for i in range(3):
                p.cyl(0.012 - i * 0.002, 0.012 - i * 0.002, 0.01, T((0.08, -0.05, i * 0.01)), mat="metal", segs=7)
        else:
            p.ball(0.012, T((0.08, -0.05, 0.03)), mat=lamp(p, "shell"), segs=(6, 4))
    else:  # pans
        pan = {"Ocean": "shell" if t == "hand" else "metal", "Gale": "gourd" if t == "hand" else "metal", "Radiant": "brass", "Metropolis": "metal"}[g]
        for s in sides:
            x = s * armw / 2 + off
            zp = H * J(p, 0.45, 0.1)
            p.lathe([(0, zp), (0.05, zp + 0.008), (0.055, zp + 0.022)], T((x, 0, 0)), mat=pan if pan != "shell" else "bone", segs=8)
            if t == "high":
                p.ring(0.05, 0.002, T((x, 0, zp - 0.006)), mat=lamp(p, "fit"), segs=8)
            else:
                for k in range(3):
                    a = k * TAU / 3
                    p.tube([(x, 0, H), (x + math.cos(a) * 0.05, math.sin(a) * 0.05, zp + 0.022)], 0.0008, mat="rope" if t == "hand" else "metal", segs=3)
        if g == "Radiant":
            dome(p, 0.018, H + 0.004, T((off, 0, 0)), mat="fit", segs=6)


# ================================================================ Microscope (scene, on its own stand)


def microscope(p, slot):
    e, g = p.era, p.region
    Z, h = F(p, 0.75, 0.06), F(p, 0.3, 0.1)
    t = tier(e)
    if slot == "shell":  # stand
        if g == "Ocean":
            blk(p, 0, 0, Z - 0.04, 0.5, 0.4, 0.04, mat="body")
            for sx in (-1, 1):
                for sy in (-1, 1):
                    p.cyl(0.02, 0.02, Z - 0.04, T((sx * 0.21, sy * 0.16, 0)), mat=pick(p, "bamboo", "metal", "body"), segs=6)
            for s in (-1, 1):
                horn(p, s * 0.25, 0, Z - 0.02, 0.07, s, mat="accent")
        elif g == "Gale":  # carved stool on one post
            p.cyl(0.24, 0.24, 0.05, T((0, 0, Z - 0.05)), mat="body", segs=10)
            p.cyl(0.07, 0.12, Z - 0.05, mat="body", segs=8)
            pegs(p, 0.09, Z * 0.4, 4, 0.08)
        elif g == "Radiant":  # turned pedestal with a lotus cap
            p.lathe([(0, 0), (0.24, 0), (0.22, 0.05), (0.08, 0.1), (0.07, Z - 0.08), (0.24, Z - 0.02), (0.24, Z), (0, Z)], mat="body", segs=10)
        else:
            if t == "high":
                p.lathe([(0, 0), (0.3, 0), (0.28, 0.06), (0.14, 0.1), (0.12, Z - 0.05), (0.25, Z)], mat="body", segs=12)
            else:
                blk(p, 0, 0, Z - 0.03, 0.5, 0.4, 0.03, mat="body")
                for sx in (-1, 1):
                    p.box((0.03, 0.35, Z - 0.03), T((sx * 0.22, 0, (Z - 0.03) / 2)), mat="metal", bevel=0)
    elif slot == "panel":  # stage or specimen dish
        if t == "hand":
            dish = {"Ocean": "bone", "Gale": "gourd", "Radiant": "brass", "Metropolis": "wood_dark"}[g]
            p.lathe([(0, Z), (0.06, Z + 0.004), (0.07, Z + 0.016)], mat=dish, segs=8)
        elif t == "machine":
            blk(p, 0, -0.02, Z + 0.06, 0.12, 0.1, 0.008, mat="fit")
            blk(p, 0, 0.05, Z, 0.12, 0.1, 0.03, mat="body")
        else:
            p.lathe([(0, Z), (0.16, Z), (0.18, Z + 0.02), (0, Z + 0.02)], mat="glass", segs=10)
    elif slot == "controls":  # lens arm
        if t == "hand":
            blk(p, 0, 0.06, Z, 0.03, 0.03, h, mat=pick(p, "bamboo" if g == "Ocean" else "wood"))
            p.box((0.02, 0.1, 0.02), T((0, 0.01, Z + h * J(p, 0.75, 0.1))), mat="wood_dark", bevel=0)
        elif t == "machine":
            p.box((0.03, 0.03, h), T((0, 0.05, Z + 0.03 + h / 2)), mat="body", bevel=0)
            for s in (-1, 1):
                disk(p, (s * 0.03, 0.05, Z + h * 0.6), J(p, 0.018, 0.15), 0.012, "x", "fit", segs=8)
        else:
            p.ring(0.2, 0.012, T((0, 0, Z + 0.25)), mat="fit", segs=10)
            for i in range(3):
                a = i * TAU / 3
                rod(p, (math.cos(a) * 0.2, math.sin(a) * 0.2, Z), (math.cos(a) * 0.2, math.sin(a) * 0.2, Z + 0.25), 0.01, mat="body")
    elif slot == "core":  # the lens
        if t == "hand":  # a water lens in a held ring
            p.ring(0.035, 0.004, T((0, -0.04, Z + h * 0.75)) @ M(rot=(0, 0, 0)), mat="fit", segs=8)
            p.ball(1.0, M(loc=(0, -0.04, Z + h * 0.75), scale=(0.032, 0.032, 0.01)), mat="glass", segs=(8, 4))
        elif t == "machine":
            p.cyl(0.016, 0.014, h * 0.7, T((0, 0, Z + 0.09)) @ M(rot=(-12, 0, 0)), mat="metal", segs=8)
            p.cyl(0.02, 0.02, 0.015, T((0, 0, Z + 0.07)), mat=lamp(p, "glass"), segs=8)
        else:
            p.ring(0.19, 0.004, T((0, 0, Z + J(p, 0.12, 0.3))), mat=lamp(p), segs=10)
    else:  # region crown
        if g == "Ocean":  # little saddle shade on two canes
            for s in (-1, 1):
                p.cyl(0.012, 0.012, 0.55, T((s * 0.2, 0.17, Z)), mat=pick(p, "bamboo", "metal", "fit"), segs=5)
            p.plate([(-0.28, 0), (-0.3, 0.04), (0, 0.12), (0.3, 0.04), (0.28, 0)], 0.2, T((0, 0.1, Z + 0.55)), mat=pick(p, "rattan", "fit"), bevel=0)
        elif g == "Gale":
            zig(p, 0.245, Z - 0.03, 0.05, 12)
        elif g == "Radiant":
            petals(p, 0.23, Z - 0.04, 8, 0.04, mat="accent", tilt=70)
        else:
            if e == "Industrial":
                steps(p, 0.16, 0.1, Z, 3, 0.02, T((0.17, 0.12, 0)), mat="fit")
            elif t == "high":
                fins(p, 0.26, Z - 0.3, Z - 0.05, 4)
            else:
                p.box((0.06, 0.02, 0.002), T((0.12, -0.1, Z + 0.001)), mat="glass", bevel=0)
        mark(p, 0.04, Z * 0.5, T((0.2 if g != "Radiant" else 0.09, -0.15, 0)))


# ================================================================ Lute (carried, on its tail)


def lute(p, slot):
    e, g = p.era, p.region
    Rb, Hb, Ln = F(p, 0.14, 0.08), F(p, 0.3, 0.08), F(p, 0.45, 0.08)
    zt = Hb + Ln
    t = tier(e)
    sm = string_mat(p)
    if g == "Ocean":  # sape: one long narrow carved body running into the neck, curled head
        w = Rb * 0.9
        if slot == "shell":
            p.box((w, 0.06, Hb * 1.5), T((0, 0.03, Hb * 0.75)), mat="body", bevel=0.2)
        elif slot == "panel":
            p.box((w * 0.85, 0.004, Hb * 1.3), T((0, -0.002, Hb * 0.75)), mat=pick(p, "paint", "wood", "glass"), bevel=0)
            for i in range(3):
                p.box((w * 0.7, 0.003, 0.006), T((0, -0.005, Hb * (0.4 + i * 0.35))), mat="accent", bevel=0)
        elif slot == "controls":  # neck and the curled head
            p.box((0.04, 0.03, Ln * 0.8), T((0, 0.01, Hb * 1.5 + Ln * 0.4)), mat="body", bevel=0)
            horn(p, 0, 0.01, Hb * 1.5 + Ln * 0.78, J(p, 0.12, 0.12), 1, mat="body")
        elif slot == "core":
            strings(p, -0.008, 0.008, -0.006, Hb * 0.2, Hb * 1.5 + Ln * 0.75, 3, r=0.0012, mat=sm)
            if t != "hand":
                for k in range(2):
                    p.cyl(0.005, 0.005, 0.03, T((-0.02, 0.01, Hb * 1.5 + Ln * (0.6 + k * 0.08))) @ M(rot=(0, 90, 0)), mat="metal", segs=5, bevel=0)
        else:
            lash(p, w * 0.6, Hb * 1.55, 0.03, M(scale=(1, 0.5, 1)), segs=6)
            p.tube([(0, 0.07, 0.02), (Rb, 0.08, Hb), (0.02, 0.06, Hb * 1.5 + Ln * J(p, 0.6, 0.1))], 0.006, mat="grip", segs=3)
        return
    if g == "Gale":  # kora: big gourd, long neck through it, hide face, two hand posts
        R = Rb * 1.3
        if slot == "shell":
            p.ball(1.0, M(loc=(0, 0.04, R), scale=(R, R * 0.7, R)), mat=pick(p, "gourd", "body"), segs=(10, 6))
        elif slot == "panel":
            disk(p, (0, -R * 0.65, R), R * 0.9, 0.004, "y", pick(p, "hide", "leather", "glass"), segs=10)
            p.box((0.02, 0.012, R * 0.9), T((0, -R * 0.7, R * 1.1)), mat="wood_dark", bevel=0)  # tall bridge
        elif slot == "controls":
            p.cyl(0.014, 0.011, zt + R * 0.5, T((0, -R * 0.5, 0.0)), mat=pick(p, "wood", "metal", "body"), segs=6)
            for i in range(3):
                p.ring(0.016, 0.004, T((0, -R * 0.5, zt + R * 0.1 - i * 0.07)), mat=pick(p, "leather", "metal", "fit"), segs=5)
        elif slot == "core":
            strings(p, -0.012, 0.012, -R * 0.72, R * 0.6, zt + R * 0.1, 6, r=0.0009, mat=sm)
        else:
            for s in (-1, 1):
                rod(p, (s * R * 0.3, -R * 0.55, R * 0.9), (s * R * 0.35, -R * 0.6, R * 1.9), 0.008, mat="wood", segs=4)
            zig(p, R * 0.98, R * 0.6, R * 0.25, 6)
        return
    if g == "Radiant":  # sitar: bottom gourd, long fretted neck, small top gourd
        R = Rb * 1.1
        if slot == "shell":
            p.ball(1.0, M(loc=(0, 0.03, R * 0.9), scale=(R, R * 0.75, R * 0.9)), mat=pick(p, "gourd", "body"), segs=(10, 6))
        elif slot == "panel":
            disk(p, (0, -R * 0.66, R * 0.95), R * 0.75, 0.004, "y", "body" if t != "high" else "glass", segs=10)
            petals(p, R * 0.3, 0, 4, R * 0.12, T((0, -R * 0.68, R * 0.95)) @ M(rot=(90, 0, 0)), tilt=0)
        elif slot == "controls":
            p.box((0.05, 0.03, zt), T((0, -R * 0.4, R * 1.6 + zt / 2 - 0.05)), mat=pick(p, "teak", "wood_dark", "body"), bevel=0)
            for i in range(4):
                p.ring(0.028, 0.002, T((0, -R * 0.42, R * 1.7 + i * zt * 0.2)) @ M(scale=(1, 0.6, 1)), mat="fit", segs=5)
        elif slot == "core":
            strings(p, -0.014, 0.014, -R * 0.47, R * 0.6, R * 1.6 + zt - 0.08, 5, r=0.0009, mat=sm)
        else:  # top gourd and pegs
            p.ball(R * 0.45, T((0, -R * 0.3, R * 1.6 + zt * 0.6)), mat=pick(p, "gourd", "body"), segs=(8, 5))
            for i in range(3):
                rod(p, (0.02, -R * 0.4, R * 1.6 + zt - 0.12 + i * 0.04), (0.05, -R * 0.4, R * 1.6 + zt - 0.12 + i * 0.04), 0.004, mat="fit", segs=4)
        return
    # Metropolis by era: figure-eight wood (hand), chrome resonator / Stroh horn / can (machine), open chrome frame (high)
    if slot == "shell":
        if t == "hand":
            p.cyl(Rb, Rb, 0.07, T((0, 0.035, Hb * 0.32)) @ M(rot=(90, 0, 0)), mat="body", segs=12)
            p.cyl(Rb * 0.78, Rb * 0.78, 0.07, T((0, 0.035, Hb * 0.78)) @ M(rot=(90, 0, 0)), mat="body", segs=12)
        elif t == "machine":
            if e == "Steampunk":  # Stroh body: a bar, no box
                p.box((0.04, 0.03, Hb), T((0, 0.0, Hb / 2)), mat="wood_dark", bevel=0)
            else:
                p.cyl(Rb, Rb, 0.08, T((0, 0.04, Hb * 0.5)) @ M(rot=(90, 0, 0)), mat="body", segs=12)
        else:
            for s in (-1, 1):
                p.tube([(0, 0, 0.0), (s * Rb, 0, Hb * 0.3), (s * Rb * 0.8, 0, Hb * 0.75), (0, 0, Hb)], 0.012, mat="body", segs=5)
    elif slot == "panel":
        if e == "Steampunk":  # the horn
            p.lathe([(0.01, 0), (0.02, 0.05), (0.07, 0.15)], M(loc=(0, -0.02, Hb * 0.55), rot=(80, 0, 0)), mat="brass", segs=10)
        elif t == "machine":
            disk(p, (0, -0.002, Hb * 0.5), Rb * 0.7, 0.004, "y", "metal", segs=10)
            p.lathe([(Rb * 0.5, 0), (Rb * 0.1, 0.02), (0, 0.022)], M(loc=(0, -0.004, Hb * 0.5), rot=(90, 0, 0)), mat="fit", segs=10)
        elif t == "high":
            p.box((Rb * 1.4, 0.004, Hb * 0.8), T((0, 0, Hb * 0.5)), mat="glass", bevel=0)
        else:
            disk(p, (0, -0.003, Hb * 0.62), Rb * J(p, 0.25, 0.1), 0.002, "y", "rubber", segs=8)
            p.box((Rb * 0.5, 0.01, 0.01), T((0, -0.008, Hb * 0.25)), mat="wood_dark", bevel=0)
    elif slot == "controls":
        p.box((0.045, 0.025, Ln), T((0, -0.005, Hb + Ln / 2 - 0.02)), mat="wood_dark" if t != "high" else "fit", bevel=0)
        if e == "Industrial":
            steps(p, 0.07, 0.025, zt - 0.02, 3, 0.03, T((0, -0.005, 0)), mat="fit", shrink=0.8)
        else:
            p.box((0.055, 0.02, J(p, 0.12, 0.15)), T((0, -0.005, zt + 0.04)), mat="wood_dark" if t != "high" else "body", bevel=0)
    elif slot == "core":
        strings(p, -0.014, 0.014, -0.022, Hb * 0.25, zt, 4 if t == "hand" else 6, r=0.0009 if t != "high" else 0.0014, mat=sm)
    else:
        if t == "high":
            fins(p, Rb * 0.5, Hb * 0.2, Hb * 0.8, 2)
        elif e == "Wasteland":
            wire = [(0, 0.07, 0.01), (Rb * 1.2, 0.08, Hb * 0.6), (0, 0.0, zt * 0.8)]
            p.tube(wire, 0.008, mat="cloth", segs=3)
        else:
            p.tube([(0, 0.07, 0.01), (Rb * 1.2, 0.08, Hb * 0.6), (Rb * 0.5, 0.06, zt * J(p, 0.85, 0.08)), (0, 0.0, zt * 0.8)], 0.008, mat="grip", segs=3)
        mark(p, Rb * 0.3, Hb * 0.15, T((Rb * 0.5, -0.04, 0)))


# ================================================================ Drum (carried)


def drum(p, slot):
    e, g = p.era, p.region
    R, H = F(p, 0.16, 0.1), F(p, 0.22, 0.1)
    t = tier(e)
    head = pick(p, "hide", "hide", "glass")
    if g == "Ocean":  # kendang: double-headed barrel lying on two feet
        L, zc = H * 1.6, R * 0.95
        if slot == "shell":
            p.lathe([(R * 0.8, 0), (R * 0.95, L * 0.4), (R * 0.9, L * 0.7), (R * 0.7, L)], M(loc=(-L / 2, 0, zc), rot=(0, 90, 0)), mat="body", segs=10)
        elif slot == "panel":
            disk(p, (-L / 2 - 0.003, 0, zc), R * 0.82, 0.006, "x", head, segs=10)
            disk(p, (L / 2 + 0.003, 0, zc), R * 0.72, 0.006, "x", head, segs=10)
        elif slot == "controls":  # Y laces or lug rods along the barrel
            n = 6
            for i in range(n):
                a = i * TAU / n
                y, z = math.cos(a), math.sin(a)
                if t == "hand":
                    p.tube([(-L / 2, y * R * 0.8, zc + z * R * 0.8), (0, y * R * 0.98, zc + z * R * 0.98), (L / 2, y * R * 0.7, zc + z * R * 0.7)], 0.002, mat="fit", segs=3)
                else:
                    rod(p, (-L * 0.45, y * R * 0.95, zc + z * R * 0.95), (L * 0.45, y * R * 0.85, zc + z * R * 0.85), 0.003, mat="metal", segs=3)
        elif slot == "core":
            for s in (-1, 1):
                blk(p, s * L * 0.3, 0, 0, 0.03, R * 1.2, zc - R * 0.85, mat="teak" if t == "hand" else "fit")
        else:
            for s in (-1, 1):
                horn(p, s * L * 0.3, -R * 0.6, 0.02, 0.06, s, mat="accent")
            if t == "high":
                p.ring(R * 0.97, 0.004, M(loc=(0, 0, zc), rot=(0, 90, 0)), mat=lamp(p), segs=10)
        return
    if g == "Gale":  # djembe goblet with a ring of pegs at the waist
        if slot == "shell":
            p.lathe([(R * 0.55, 0), (R * 0.45, H * 0.35), (R * 0.4, H * 0.55), (R * 0.9, H * 0.85), (R, H * 1.4)], mat=pick(p, "wood", "body", "body"), segs=10)
        elif slot == "panel":
            p.cyl(R * 1.03, R * 1.03, 0.006, T((0, 0, H * 1.4)), mat=head, segs=10)
        elif slot == "controls":
            if t == "hand":  # rope zigzag
                pts = []
                for i in range(13):
                    a = i * TAU / 12
                    rr, zz = (R * 1.03, H * 1.35) if i % 2 == 0 else (R * 0.95, H * 1.05)
                    pts.append((math.cos(a) * rr, math.sin(a) * rr, zz))
                p.tube(pts, 0.002, mat="rope", segs=3)
            else:
                for i in range(6):
                    a = i * TAU / 6
                    rod(p, (math.cos(a) * R * 1.02, math.sin(a) * R * 1.02, H * 1.0), (math.cos(a) * R * 1.04, math.sin(a) * R * 1.04, H * 1.38), 0.004, mat="metal", segs=3)
        elif slot == "core":
            pegs(p, R * 0.45, H * 0.45, 6, R * 0.35)
        else:
            zig(p, R * 0.93, H * 0.95, H * 0.15, 10)
            if t == "high":
                p.ring(R * 0.5, 0.004, T((0, 0, H * 0.3)), mat=lamp(p), segs=8)
        return
    if g == "Radiant":  # tabla pair: wooden dayan, brass bayan, black syahi on both heads
        rd, rb = R * 0.55, R * 0.8
        xd, xb = -R * 0.6, R * 0.8
        if slot == "shell":
            p.lathe([(rd * 0.9, 0), (rd * 1.05, H * 0.5), (rd, H)], T((xd, 0, 0)), mat=pick(p, "wood", "body"), segs=10)
            p.lathe([(rb * 0.5, 0), (rb, H * 0.3), (rb * 0.95, H * 0.6), (rb * 0.85, H * 0.75)], T((xb, 0, 0)), mat=pick(p, "brass", "fit", "body"), segs=10)
        elif slot == "panel":
            p.cyl(rd * 1.02, rd * 1.02, 0.005, T((xd, 0, H)), mat=head, segs=10)
            p.cyl(rb * 0.87, rb * 0.87, 0.005, T((xb, 0, H * 0.75)), mat=head, segs=10)
        elif slot == "controls":
            if t == "hand":  # leather braces with wooden blocks
                for i in range(8):
                    a = i * TAU / 8
                    rod(p, (xd + math.cos(a) * rd * 0.95, math.sin(a) * rd * 0.95, 0.01), (xd + math.cos(a) * rd * 1.03, math.sin(a) * rd * 1.03, H), 0.0015, mat="leather", segs=3)
                for i in range(4):
                    a = i * TAU / 4 + 0.4
                    p.cyl(0.012, 0.012, 0.03, T((xd + math.cos(a) * rd * 1.07, math.sin(a) * rd * 1.07, H * 0.25)), mat="wood_dark", segs=5, bevel=0)
            else:
                for i in range(6):
                    a = i * TAU / 6
                    rod(p, (xd + math.cos(a) * rd * 1.03, math.sin(a) * rd * 1.03, 0.01), (xd + math.cos(a) * rd * 1.03, math.sin(a) * rd * 1.03, H), 0.003, mat="metal", segs=3)
        elif slot == "core":  # syahi
            p.cyl(rd * 0.35, rd * 0.35, 0.003, T((xd, 0, H + 0.004)), mat="rubber" if t != "high" else lamp(p, "rubber"), segs=8, bevel=0)
            p.cyl(rb * 0.3, rb * 0.3, 0.003, T((xb + rb * 0.2, 0, H * 0.75 + 0.004)), mat="rubber", segs=8, bevel=0)
        else:  # cloth rings the pair sits on
            for x, r in ((xd, rd), (xb, rb)):
                p.ring(r * 0.75, 0.012, T((x, 0, 0.005)), mat="cloth", segs=8, square=False)
            petals(p, rb * 0.95, H * 0.35, 4, 0.02, T((xb, 0, 0)), tilt=70)
        return
    # Metropolis: upright snare / timpani / oil drum / chrome pad by era
    if slot == "shell":
        if e == "Steampunk":  # kettle drum bowl on three legs
            p.lathe([(0, H * 0.2), (R * 0.6, H * 0.25), (R, H * 0.7), (R * 1.05, H)], mat="brass", segs=12)
            for i in range(3):
                a = i * TAU / 3
                rod(p, (math.cos(a) * R * 0.5, math.sin(a) * R * 0.5, H * 0.3), (math.cos(a) * R * 0.9, math.sin(a) * R * 0.9, 0), 0.006, mat="metal", segs=4)
        elif t == "high":
            p.cyl(R * 1.1, R * 1.1, 0.05, mat="body", segs=12)
        else:
            p.cyl(R, R, H, mat="body", segs=12 if e != "Ancient" else 6)
    elif slot == "panel":
        z = 0.05 if t == "high" else H
        p.cyl(R * 1.03, R * 1.03, 0.006, T((0, 0, z)), mat=head if e != "Wasteland" else "rubber", segs=12 if e != "Ancient" else 6)
    elif slot == "controls":
        if t == "hand":
            pts = []
            for i in range(13):
                a = i * TAU / 12
                pts.append((math.cos(a) * R * 1.02, math.sin(a) * R * 1.02, H * 0.95 if i % 2 == 0 else H * 0.08))
            p.tube(pts, 0.002, mat="rope", segs=3)
        elif t == "machine" and e != "Steampunk":
            for i in range(6):
                a = i * TAU / 6
                rod(p, (math.cos(a) * R * 1.03, math.sin(a) * R * 1.03, H * 0.1), (math.cos(a) * R * 1.03, math.sin(a) * R * 1.03, H * 0.95), 0.004, mat="metal", segs=3)
        else:
            p.ring(R * 1.04, 0.005, T((0, 0, (H if e == "Steampunk" else 0.05) - 0.004)), mat=lamp(p, "fit"), segs=12)
    elif slot == "core":  # sticks
        z = 0.05 if t == "high" else H
        for s in (-1, 1):
            rod(p, (s * R * 0.3, -R * 0.3, z + 0.01), (s * R * 0.9, -R * 1.2, z + J(p, 0.04, 0.3)), 0.005, mat="wood" if t != "high" else "fit", segs=4)
    else:
        if e == "Industrial":
            steps(p, R * 1.8, R * 1.8, 0, 2, 0.01, mat="fit", shrink=0.85)
        elif t == "high":
            fins(p, R * 1.1, 0.0, 0.05, 4)
        else:
            mark(p, R, H * 0.5)
            if e in ("Primal", "Agrarian", "Mercantile"):
                p.band(R, H * 0.5, h=0.02)


# ================================================================ Keyboard (scene, floor-standing)


def keyboard(p, slot):
    e, g = p.era, p.region
    W, Zk = F(p, 1.2, 0.08), F(p, 0.72, 0.05)
    D = 0.45
    t = tier(e)
    if g in ("Ocean", "Gale") or (g == "Radiant" and t == "hand"):
        # struck bars: Ocean gender in a horned frame over bamboo tubes, Gale balafon over gourds, Radiant jal tarang bowls
        Zb = Zk * (0.55 if g == "Ocean" else 0.7)
        n = 7
        xs = [-W * 0.4 + W * 0.8 * i / (n - 1) for i in range(n)]
        if g == "Radiant":  # bowls of water in a row on a low platform
            if slot == "shell":
                blk(p, 0, 0, 0, W, D * 0.7, 0.12, mat="body")
            elif slot == "panel":
                for i, x in enumerate(xs):
                    r = 0.09 - i * 0.006
                    p.lathe([(0, 0.12), (r * 0.5, 0.12), (r, 0.12 + r * 0.8), (r * 1.05, 0.12 + r * 0.9)], T((x, 0, 0)), mat=("ceramic", "brass")[i % 2], segs=8)
            elif slot == "controls":
                for s in (-1, 1):
                    rod(p, (W * 0.2 * s, -D * 0.3, 0.13), (W * 0.25 * s, -D * 0.5, 0.14), 0.004, mat="bamboo", segs=3)
            elif slot == "core":
                for i, x in enumerate(xs):
                    r = 0.09 - i * 0.006
                    p.cyl(r * 0.9, r * 0.9, 0.003, T((x, 0, 0.12 + r * J(p, 0.6, 0.15))), mat="glass", segs=8, bevel=0)
            else:
                for s in (-1, 1):
                    dome(p, 0.06, 0.12, T((s * W * 0.52, 0, 0)), mat="fit", segs=8)
                p.box((W * 1.02, 0.006, 0.03), T((0, -D * 0.36, 0.07)), mat="accent", bevel=0)
            return
        if slot == "shell":  # frame
            for s in (-1, 1):
                blk(p, s * W * 0.5, 0, 0, 0.08, D * 0.8, Zb, mat="body")
            for y in (-1, 1):
                p.box((W + 0.08, 0.05, 0.05), T((0, y * D * 0.3, Zb)), mat="body", bevel=0)
            if g == "Gale":  # curved front rail
                p.tube([(-W * 0.5, -D * 0.42, Zb * 0.6), (0, -D * 0.5, Zb * 0.45), (W * 0.5, -D * 0.42, Zb * 0.6)], 0.02, mat="body", segs=5)
        elif slot == "panel":  # bars
            for i, x in enumerate(xs):
                L = D * (0.75 - i * 0.04)
                p.box((W * 0.08, L, 0.03), T((x, 0, Zb + 0.04)), mat=pick(p, "wood" if g == "Gale" else "brass", "metal", lamp(p, "glass")), bevel=0)
        elif slot == "controls":  # mallets
            for s in (-1, 1):
                rod(p, (s * W * 0.2, -D * 0.6, 0.02), (s * W * 0.25, -D * 0.75, J(p, 0.05, 0.3)), 0.008, mat="wood", segs=4)
                p.ball(0.025, T((s * W * 0.25, -D * 0.75, 0.05)), mat="rubber" if t != "hand" else "hide", segs=(5, 3))
        elif slot == "core":  # resonators under each bar
            for i, x in enumerate(xs):
                k = 1 - i * 0.07
                if g == "Gale":
                    p.ball(0.07 * k, T((x, 0, Zb - 0.08 * k)), mat=pick(p, "gourd", "metal", "body"), segs=(6, 4))
                else:
                    p.cyl(0.03, 0.03, Zb * 0.8 * k, T((x, 0, Zb * (1 - 0.8 * k))), mat=pick(p, "bamboo", "metal", "body"), segs=6)
        else:
            if g == "Ocean":
                for s in (-1, 1):
                    horn(p, s * (W * 0.5 + 0.04), 0, Zb + 0.02, 0.16, s, mat="accent")
            else:
                pegs(p, 0.04, Zb * 0.5, 4, 0.08, T((-W * 0.5, 0, 0)))
                pegs(p, 0.04, Zb * 0.5, 4, 0.08, T((W * 0.5, 0, 0)))
            if t == "high":
                p.box((W * 0.9, 0.006, 0.008), T((0, -D * 0.32, Zb + 0.02)), mat=lamp(p), bevel=0)
        return
    # keyed cases: Radiant harmonium (machine / high), Metropolis spinet / deco upright / organ / scrap / chrome slab
    if slot == "shell":
        if g == "Radiant":
            blk(p, 0, 0, Zk - 0.25, W * 0.7, D * 0.8, 0.25, mat="body")
            legs = (-1, 1)
            for sx in legs:
                for sy in legs:
                    blk(p, sx * W * 0.3, sy * D * 0.33, 0, 0.05, 0.05, Zk - 0.25, mat="body")
        elif e == "Industrial":
            blk(p, 0, D * 0.2, 0, W, D * 0.6, 1.2, mat="body")
            blk(p, 0, -D * 0.15, Zk - 0.05, W, D * 0.4, 0.05, mat="body")
        elif e == "Steampunk":
            blk(p, 0, D * 0.2, 0, W, D * 0.6, Zk + 0.35, mat="wood_dark")
            blk(p, 0, -D * 0.1, Zk - 0.05, W, D * 0.3, 0.05, mat="wood_dark")
        elif t == "high":
            p.box((W, D * 0.6, 0.06), T((0, 0, Zk)), mat="body", bevel=0.3)
        else:
            blk(p, 0, 0, Zk - 0.15, W, D * 0.6, 0.15, mat="body" if e != "Wasteland" else "wood")
    elif slot == "panel":  # keys
        w = W * (0.6 if g == "Radiant" else 0.9)
        zt = Zk + 0.02
        yk = -D * 0.25
        blk(p, 0, yk, zt - 0.02, w, 0.15, 0.02, mat="bone" if t != "high" else "glass")
        for i in range(8):
            if i % 7 in (2, 6):
                continue
            x = -w * 0.45 + w * 0.9 * i / 7
            blk(p, x, yk + 0.03, zt, w * 0.045, 0.09, 0.012, mat="rubber" if t != "high" else lamp(p, "rubber"))
    elif slot == "controls":  # legs, stops or pedals
        if g == "Radiant":
            for i in range(4):
                p.cyl(0.012, 0.012, 0.03, T((-W * 0.25 + i * W * 0.1, -D * 0.35, Zk - 0.12)) @ M(rot=(90, 0, 0)), mat="bone", segs=6, bevel=0)
        elif t == "high":
            p.lathe([(0, 0), (0.25, 0), (0.2, 0.03), (0.05, 0.05), (0.04, Zk - 0.03), (0.1, Zk - 0.03)], mat="fit", segs=10)
        else:
            for s in (-1, 1):
                blk(p, s * W * 0.45, -D * 0.2, 0, 0.05, 0.05, Zk - 0.05, mat="body" if e != "Wasteland" else "wood")
            for s in (-1, 0, 1):
                blk(p, s * 0.06, -D * 0.15, 0.02, 0.03, 0.12, 0.015, mat="fit")
    elif slot == "core":  # bellows / pipes / lid
        if g == "Radiant":  # hinged bellows at the back of the box
            for k in range(3):
                p.box((W * 0.6, 0.02, 0.12 - k * 0.02), M(loc=(0, D * 0.4 + k * 0.025, Zk - 0.06), rot=(J(p, 8, 0.5) * k, 0, 0)), mat=("cloth", "body")[k % 2], bevel=0)
        elif e == "Steampunk":
            for i in range(7):
                x = -W * 0.4 + W * 0.8 * i / 6
                hh = (0.5 + 0.35 * math.sin(i / 6 * math.pi)) * J(p, 1.0, 0.08)
                p.cyl(0.03, 0.03, hh, T((x, D * 0.35, Zk + 0.35)), mat="brass", segs=8)
            p.ball(0.02, T((0, D * 0.35 - 0.04, Zk + 0.45)), mat=lamp(p), segs=(5, 3))
        elif e == "Industrial":
            steps(p, W * 1.02, D * 0.65, 1.2, 3, 0.04, T((0, D * 0.2, 0)), mat="fit", shrink=0.85)
        elif t == "high":
            p.box((W * 0.9, 0.004, 0.2), M(loc=(0, D * 0.25, Zk + 0.15), rot=(-10, 0, 0)), mat=lamp(p, "glass"), bevel=0)
        elif e == "Wasteland":
            p.cyl(0.12, 0.1, 0.08, T((W * 0.35, D * 0.2, Zk)) @ M(rot=(-80, 0, 0)), mat="rubber", segs=10)
        else:  # spinet lid propped open
            p.box((W, D * 0.6, 0.015), T((0, D * 0.3, Zk)) @ M(rot=(J(p, 35, 0.2), 0, 0)) @ T((0, -D * 0.3, 0.008)), mat="body", bevel=0)
    else:
        if g == "Radiant":
            petals(p, 0.05, Zk + 0.001, 6, 0.025, T((W * 0.25, D * 0.1, 0)), tilt=80)
            dome(p, 0.05, Zk, T((-W * 0.28, D * 0.15, 0)), mat="fit", segs=8)
        elif t == "high":
            fins(p, W * 0.45, Zk - 0.4, Zk - 0.05, 2, M(scale=(1, 0.3, 1)))
        elif e in ("Industrial", "Steampunk"):
            p.box((W * 0.5, 0.015, 0.2), M(loc=(0, D * (-0.12 if e == "Industrial" else 0.0), Zk + (0.9 if e == "Industrial" else 0.25)), rot=(-15, 0, 0)), mat="body", bevel=0)
        else:
            p.box((W * 0.4, 0.015, 0.18), M(loc=(0, D * 0.05, Zk + 0.12), rot=(-15, 0, 0)), mat="wood_dark", bevel=0)
        mark(p, 0.05, Zk * 0.5, T((W * 0.4, -D * 0.3, 0)))


# ================================================================ MusicBox (carried)


def music_box(p, slot):
    e, g = p.era, p.region
    W, D, H = F(p, 0.16, 0.1), F(p, 0.11, 0.1), F(p, 0.08, 0.1)
    t = tier(e)
    if t == "hand":
        if g == "Ocean":  # angklung: bamboo tubes in a frame, shaken by the top rail
            Ht = 0.32
            if slot == "shell":
                for s in (-1, 1):
                    p.cyl(0.008, 0.008, Ht, T((s * W * 0.6, 0, 0.03)), mat="bamboo", segs=5)
                p.box((W * 1.3, 0.02, 0.02), T((0, 0, Ht + 0.03)), mat="bamboo", bevel=0)
            elif slot == "panel":
                for s in (-0.25, 0.25):
                    L = Ht * (0.9 if s < 0 else J(p, 0.7, 0.1))
                    p.cyl(0.02, 0.02, L, T((s * W, 0, 0.04)), mat="bamboo", segs=6)
            elif slot == "controls":
                p.box((W * 1.2, 0.015, 0.01), T((0, 0, Ht * 0.6)), mat="bamboo", bevel=0)
            elif slot == "core":  # base tube the frame rattles in
                p.cyl(0.02, 0.02, W * 1.4, M(loc=(-W * 0.7, 0, 0.02), rot=(0, 90, 0)), mat="bamboo", segs=6)
            else:
                lash(p, 0.012, Ht * 0.6, 0.02, T((W * 0.6, 0, 0)), segs=5)
                horn(p, -W * 0.65, 0, Ht + 0.03, 0.05, -1, mat="accent")
            return
        if g == "Gale":  # mbira: tined board on a gourd
            if slot == "shell":
                p.ball(1.0, M(loc=(0, 0.01, H * 0.8), scale=(W * 0.7, D * 0.7, H * 0.8)), mat="gourd", segs=(8, 5))
            elif slot == "panel":
                p.box((W * 0.8, 0.012, H * 1.4), M(loc=(0, -D * 0.5, H * 1.1), rot=(-15, 0, 0)), mat="wood", bevel=0)
            elif slot == "controls":  # tines
                for i in range(7):
                    L = H * (0.7 + 0.25 * math.sin(i / 6 * math.pi)) * J(p, 1.0, 0.06)
                    p.box((0.006, 0.003, L), M(loc=(-W * 0.3 + i * W * 0.1, -D * 0.58, H * 0.9 + L * 0.4), rot=(-15, 0, 0)), mat="iron", bevel=0)
            elif slot == "core":
                p.box((W * 0.7, 0.008, 0.008), M(loc=(0, -D * 0.6, H * 1.25), rot=(-15, 0, 0)), mat="iron", bevel=0)
            else:
                zig(p, W * 0.68, H * 0.6, H * 0.4, 8)
                for i in range(4):
                    p.ball(0.006, T((-W * 0.3 + i * W * 0.2, -D * 0.52, H * 0.45)), mat="bone", segs=(4, 3))
            return
        if g == "Radiant":  # shruti box: pumped bellows box with stops
            if slot == "shell":
                blk(p, 0, 0, 0, W * 1.2, D, H * 0.6, mat="body")
            elif slot == "panel":
                for k in range(3):
                    p.box((W * 1.15, D * 0.95, 0.008), T((0, 0, H * 0.6)) @ M(rot=(J(p, 10, 0.4) * (k + 1) / 3, 0, 0)) @ T((0, D * 0.45, k * 0.012)), mat=("cloth", "body", "cloth")[k], bevel=0)
            elif slot == "controls":
                for i in range(4):
                    p.box((W * 0.15, 0.006, H * 0.2), T((-W * 0.4 + i * W * 0.26, -D / 2 - 0.004, H * 0.3)), mat="bone", bevel=0)
            elif slot == "core":
                for i in range(3):
                    p.ball(0.006, T((-W * 0.4 + i * W * 0.4, -D / 2 - 0.004, H * 0.08)), mat="fit", segs=(4, 3))
            else:
                petals(p, W * 0.1, H * 0.62, 5, 0.012, T((W * 0.35, 0, 0)), tilt=80)
            return
        # Metropolis hand-made: wooden box with an open lid
    if slot == "shell":
        if t == "hand":
            blk(p, 0, 0, 0, W, D, H, mat="body", b=0.06)
        else:
            housing(p, W, D, H)
    elif slot == "panel":  # lid, horn or light top
        if t == "hand":
            ang = J(p, 65, 0.2)
            p.box((W * 1.02, D, 0.012), T((0, D / 2, H)) @ M(rot=(ang, 0, 0)) @ T((0, -D / 2, 0.006)), mat="body", bevel=0)
        elif t == "machine":
            p.box((W * 0.6, 0.004, H * 0.45), T((0, -D / 2 - 0.003, H * 0.5)), mat="glass", bevel=0)
        else:
            p.ring(min(W, D) * 0.32, 0.003, T((0, -D / 2 - 0.003, H * 0.5)) @ M(rot=(90, 0, 0)), mat=lamp(p), segs=8)
    elif slot == "controls":  # crank or key
        if t == "high":
            p.cyl(0.006, 0.006, 0.01, T((W / 2 + 0.002, 0, H * 0.5)) @ M(rot=(0, 90, 0)), mat="fit", segs=6, bevel=0)
        else:
            p.tube([(W / 2, 0, H * 0.5), (W / 2 + 0.02, 0, H * 0.5), (W / 2 + 0.02, -0.025, H * 0.3)], 0.003, mat="metal", segs=4)
            p.cyl(0.006, 0.006, 0.02, T((W / 2 + 0.02, -0.025, H * 0.3)) @ M(rot=(0, 90, 0)), mat="grip", segs=5)
    elif slot == "core":  # comb and pinned drum
        z = H * (0.3 if t == "hand" else 0.75)
        if t == "high":
            p.ball(H * 0.18, T((0, 0, H + 0.02)), mat=lamp(p), segs=(6, 4))
        else:
            p.cyl(H * 0.15, H * 0.15, W * 0.5, T((-W * 0.25, D * 0.1, z)) @ M(rot=(0, 90, 0)), mat="brass", segs=8)
            p.box((W * 0.45, D * 0.3, 0.004), T((0, -D * 0.1, z - 0.005)), mat="steel", bevel=0)
    else:
        badge(p, -W * 0.3, -D / 2 - 0.004, H * 0.35, 0.025)
        if g == "Metropolis" and t == "hand":  # tiny dancer
            p.lathe([(0, 0), (0.012, 0.004), (0.004, 0.02), (0.006, 0.03), (0, 0.04)], T((W * 0.25, -D * 0.1, H * 0.3)), mat="bone", segs=6)
        elif e == "Steampunk":
            gear(p, 0.015, T((W * 0.3, -D / 2 - 0.004, H * 0.5)) @ M(rot=(90, 0, 0)))


# ================================================================ BoardGame (carried)


def board_game(p, slot):
    e, g = p.era, p.region
    S = F(p, 0.32, 0.08)
    t = tier(e)
    light = pick(p, "bone", "metal", lamp(p, "glass"))
    dark = pick(p, "stone_dark", "rubber", "fit")
    if g in ("Ocean", "Gale"):  # mancala: Ocean congkak boat with horned ends, Gale oware on a carved pedestal
        L, w = S * 1.5, S * 0.45
        z = 0.05 if g == "Ocean" else 0.12
        n = 7 if g == "Ocean" else 6
        xs = [-L * 0.36 + L * 0.72 * i / (n - 1) for i in range(n)]
        if slot == "shell":
            if g == "Ocean":
                p.plate([(-L / 2, z * 0.6), (-L * 0.4, 0), (L * 0.4, 0), (L / 2, z * 0.6), (L / 2, z), (-L / 2, z)], w, mat="body", bevel=0)
            else:
                blk(p, 0, 0, z - 0.04, L, w, 0.04, mat="body")
                p.lathe([(w * 0.35, 0), (w * 0.2, z * 0.3), (w * 0.18, z * 0.7), (w * 0.3, z - 0.04)], M(scale=(1.6, 1, 1)), mat="body", segs=8)
        elif slot == "panel":  # pits and stores
            for row in (-1, 1):
                for x in xs:
                    p.cyl(w * 0.16, w * 0.12, 0.004, T((x, row * w * 0.22, z)), mat="wood_dark" if t != "high" else lamp(p, "glass"), segs=4, bevel=0)
            for s in (-1, 1):
                p.cyl(w * 0.24, w * 0.2, 0.004, T((s * L * 0.45, 0, z)), mat="wood_dark", segs=8, bevel=0)
        elif slot == "controls":  # seeds or counters in the pits
            for i in range(6):
                x = xs[i % n]
                p.ball(w * 0.05, M(loc=(x + (i % 2) * 0.006, -w * 0.22, z + 0.005), scale=(1.3, 1, 0.7)), mat=light, segs=(4, 3))
        elif slot == "core":
            for i in range(5):
                p.ball(w * 0.06, M(loc=(L * 0.45 + (i % 2) * 0.01, (i - 2) * 0.008, z + 0.006), scale=(1.3, 1, 0.7)), mat=dark, segs=(4, 3))
        else:
            if g == "Ocean":
                for s in (-1, 1):
                    horn(p, s * L / 2, 0, z, 0.05, s, mat="accent")
            else:
                pegs(p, w * 0.2, z * 0.4, 4, w * 0.25)
                zig(p, w * 0.32, z * 0.15, z * 0.1, 6)
            if t == "machine":  # tally dial
                disk(p, (0, -w / 2 - 0.004, z * 0.6), 0.015, 0.004, "y", "metal", segs=6)
            elif e == "Ancient":
                mark(p, 0.015, z * 0.5, T((L * 0.3, -w * 0.4, 0)))
        return
    if g == "Radiant":  # chaupar: cross-shaped cloth board with cowries and cone pieces
        arm, w = S * 0.75, S * 0.25
        z = 0.008 if t == "hand" else 0.03
        if slot == "shell":
            if t == "hand":
                for rot in (0, 90):
                    p.box((arm * 2, w, z), M(loc=(0, 0, z / 2), rot=(0, 0, rot)), mat="cloth", bevel=0)
            else:
                blk(p, 0, 0, 0, arm * 2, arm * 2, z, mat="body", b=0.05)
        elif slot == "panel":  # squares along the arms
            for rot in (0, 90):
                for k in range(-2, 3):
                    if k == 0:
                        continue
                    for j in (-1, 1):
                        p.box((w * 0.28, w * 0.28, 0.002), M(loc=(0, 0, z + 0.001), rot=(0, 0, rot)) @ T((k * w * 0.38, j * w * 0.3, 0)), mat="accent", bevel=0)
        elif slot == "controls":  # cone pieces
            for i in range(4):
                a = i * TAU / 4 + 0.785
                p.cyl(0.012, 0.0, 0.03, T((math.cos(a) * w * 0.6, math.sin(a) * w * 0.6, z)), mat=("accent", "fit", light, "paint")[i], segs=4, bevel=0)
        elif slot == "core":  # cowries
            for i in range(4):
                p.ball(0.008, M(loc=(arm * 0.2 + i * 0.015, -arm * 0.75, z + 0.004), scale=(1.4, 1, 0.6), rot=(0, 0, J(p, 30, 1))), mat="bone", segs=(5, 3))
        else:
            if t == "hand":
                p.lathe([(0, 0), (0.03, 0.005), (0.035, 0.03), (0.02, 0.05)], T((arm * 0.8, arm * 0.8, 0)), mat="cloth", segs=6)  # pouch
                petals(p, w * 0.25, z + 0.001, 4, 0.01, tilt=85)
            else:
                dome(p, w * 0.3, z, mat="fit", segs=8)
        return
    # Metropolis: chessboard by era
    z = 0.012 if t != "machine" else 0.05
    def cell(i, j):
        return (-S * 0.375 + S * 0.25 * i, -S * 0.375 + S * 0.25 * j)

    def piece(x, y, mat, tall):
        if t == "high":
            p.cyl(S * 0.05, S * 0.0, S * 0.1 * tall, T((x, y, z + 0.004)), mat=mat, segs=6)
        else:
            p.lathe([(0, 0), (S * 0.05, 0), (S * 0.04, S * 0.02), (S * 0.02, S * 0.06 * tall), (S * 0.03, S * 0.09 * tall), (0, S * 0.1 * tall)], T((x, y, z)), mat=mat, segs=6)

    if slot == "shell":
        if e == "Industrial":
            steps(p, S * 1.1, S * 1.1, 0, 3, z / 3 + 0.01, mat="body", shrink=0.93)
        else:
            blk(p, 0, 0, 0, S, S, z, mat="body", b=0.1 if t == "high" else 0.0)
    elif slot == "panel":
        zz = z + (0.02 if e == "Industrial" else 0)
        for i in range(4):
            for j in range(4):
                if (i + j) % 2 == 0:
                    x, y = cell(i, j)
                    p.box((S * 0.25, S * 0.25, 0.002), T((x, y, zz + 0.001)), mat=dark if t != "high" else lamp(p, "glass"), bevel=0)
    elif slot == "controls":
        for k in range(3):
            x, y = cell(k, 0)
            piece(x, y, light, J(p, 1.0, 0.2) if k == 1 else 0.8)
    elif slot == "core":
        for k in range(3):
            x, y = cell(k + 1, 3)
            piece(x, y, dark, J(p, 1.0, 0.2) if k == 1 else 0.8)
    else:
        if e == "Steampunk":
            gear(p, S * 0.08, T((S * 0.62, 0, 0.02)), mat="brass")
            p.ball(0.008, T((S * 0.62, 0, 0.04)), mat=lamp(p), segs=(4, 3))
        elif t == "high":
            fins(p, S * 0.55, 0.0, z, 4)
        else:
            blk(p, S * 0.7, 0, 0, S * 0.25, S * 0.4, S * 0.08, mat="body")  # piece box
        if e != "Steampunk":
            mark(p, 0.015, z * 0.5, T((-S * 0.4, -S * 0.5, 0)))


for _g in REGIONS:
    regional("Spectacles", _g)(spectacles)
    regional("Scale", _g)(scale)
    regional("Microscope", _g)(microscope)
    regional("Lute", _g)(lute)
    regional("Drum", _g)(drum)
    regional("Keyboard", _g)(keyboard)
    regional("MusicBox", _g)(music_box)
    regional("BoardGame", _g)(board_game)
