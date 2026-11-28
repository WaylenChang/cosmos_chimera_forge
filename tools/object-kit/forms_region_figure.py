"""Four-planet forms of the figures (cosmos_chimera everyday-objects.md#四星球形體, Q-A38 batch 4, figures).

Automaton, Doll, Idol and Mask for Ocean, Gale, Radiant and Metropolis in all 8 eras. Slots and frames are
forms_figure.py's (body / head / trim; Z up, front -Y, origin at the floor contact; a mask stands on its chin edge with
the face toward -Y). The figures stay original, generic shapes (round or block heads, simple features).
Glow: the 3C rule (forms_region_device.lamp): only Steampunk, Future, Wasteland and Ancient draw glow, as eyes, seams
and halos.

Each region keeps one silhouette and swaps the mechanism by tier (hand-made: wind paddles, strings, carving, cloth;
machine: keys, gears, rivets, pipes; high-tech: light eyes and halo rings):
- Ocean: rattan wind-figure on a bamboo pole, sarong doll with a horned headdress, carved post figure under a saddle
  canopy on a teak plinth, long oval mask with horn tips and lashed cheeks.
- Gale: carved figure on a stool base with string-pulled arms, long-necked doll with bead collars, tall figure on a
  stepped mud plinth bristling with beam pegs, elongated mask with a zigzag face and a peg crown.
- Radiant: string marionette hanging from a domed frame, cloth doll with a petal skirt and dome crown, seated figure
  on a lotus plinth with a halo, round mask with a dome crown and a petal ring.
- Metropolis by era: iron mannequin, deco steps, brass clockwork, scrap, chrome fins.
"""
import math

from mathutils import Matrix

from forms_figure import blk, eyes, limb
from forms_region_device import lamp, pick, tier
from forms_region_pilot import dome, fins, gear, horn, lash, pegs, petals, steps, zig
from forms_tools import disk, rod
from kit_forms import F, J, regional
from kit_lib import M, REGIONS

T = Matrix.Translation
TAU = math.tau


# ================================================================ Automaton (scene)


def automaton(p, slot):
    e, g = p.era, p.region
    t = tier(e)
    H = F(p, {"hand": 1.4, "machine": 1.3, "high": 1.25}[t], 0.06)
    zn = H * 0.82
    hr = H * 0.09
    if t == "hand":
        if g == "Ocean":  # rattan wind-figure on a bamboo pole, paddle arms turn in the wind
            if slot == "body":
                p.cyl(0.025, 0.022, zn, mat="bamboo", segs=6)
                p.lathe([(0.05, zn * 0.5), (0.15, zn * 0.6), (0.13, zn - 0.04), (0.05, zn)], mat="rattan", segs=8)
                rod(p, (-0.2, 0, zn - 0.08), (0.2, 0, zn - 0.08), 0.01, mat="bamboo", segs=4)
            elif slot == "head":
                blk(p, 0, 0, zn, hr * 1.8, hr * 1.4, hr * 1.8, mat="teak")
                eyes(p, hr * 0.4, -hr * 0.72, zn + hr * 1.0, hr * 0.15, mat="bone")
                for s in (-1, 1):
                    horn(p, s * hr * 0.9, 0, zn + hr * 1.8, hr * 1.2, s, mat="accent")
            else:  # paddles at both arm ends
                for s in (-1, 1):
                    p.box((0.02, 0.003, J(p, 0.18, 0.15)), M(loc=(s * 0.22, -0.01, zn - 0.08), rot=(0, s * 30, 0)), mat="teak", bevel=0)
                lash(p, 0.03, zn * 0.45, 0.04, segs=6)
            return
        if g == "Gale":  # carved figure on a stool, arms raised by pull strings
            if slot == "body":
                p.cyl(0.18, 0.18, 0.05, T((0, 0, 0.3)), mat="body", segs=10)
                p.cyl(0.08, 0.12, 0.3, mat="body", segs=8)
                p.lathe([(0.06, 0.35), (0.12, 0.35 + (zn - 0.35) * 0.4), (0.1, zn - 0.03), (0.04, zn)], mat="body", segs=8)
                for s in (-1, 1):
                    limb(p, (s * 0.1, 0, zn - 0.05), (s * 0.18, -0.05, zn + J(p, 0.05, 0.6)), 0.02, mat="body")
            elif slot == "head":
                p.lathe([(0.03, zn), (0.04, zn + 0.08)], mat="body", segs=6)  # long neck
                p.ball(1.0, M(loc=(0, 0, zn + 0.08 + hr), scale=(hr, hr * 0.8, hr * 1.3)), mat="body", segs=(8, 5))
                eyes(p, hr * 0.35, -hr * 0.78, zn + 0.08 + hr * 1.1, hr * 0.12, mat="bone")
            else:
                for s in (-1, 1):
                    p.tube([(s * 0.18, -0.05, zn + 0.05), (s * 0.12, -0.12, 0.5), (0, -0.14, 0.36)], 0.0015, mat="rope", segs=3)
                zig(p, 0.12, zn * 0.6, 0.06, 8)
                pegs(p, 0.17, 0.32, 4, 0.06)
            return
        if g == "Radiant":  # string marionette hanging from a domed frame
            Hf = H * 1.15
            if slot == "body":
                for s in (-1, 1):
                    p.cyl(0.02, 0.02, Hf, T((s * 0.3, 0.12, 0)), mat="wood", segs=6)
                p.box((0.7, 0.04, 0.04), T((0, 0.12, Hf)), mat="wood", bevel=0)
                p.lathe([(0.04, H * 0.4), (0.16, H * 0.45), (0.1, zn - 0.02), (0.03, zn)], mat="cloth", segs=8)  # flared skirt
                for s in (-1, 1):
                    limb(p, (s * 0.08, 0, zn - 0.04), (s * 0.16, -0.04, zn - H * 0.25), 0.012, mat="wood")
            elif slot == "head":
                p.ball(hr, T((0, 0, zn + hr * 0.9)), mat="wood", segs=(8, 5))
                eyes(p, hr * 0.38, -hr * 0.95, zn + hr, hr * 0.14, mat="paint")
                p.cyl(hr * 0.9, hr * 1.0, hr * 0.4, T((0, 0, zn + hr * 1.6)), mat="accent", segs=8)
            else:
                dome(p, 0.12, Hf + 0.02, T((0, 0.12, 0)), mat="fit", segs=8)
                for x in (-0.16, 0, 0.16):
                    p.tube([(x * 0.6, 0.05, Hf), (x, -0.02, zn + (0.0 if x else hr * 2))], 0.0012, mat="rope", segs=3)
            return
        # Metropolis hand-made: iron-jointed mannequin on a tripod stand
        if slot == "body":
            for i in range(3):
                a = i * TAU / 3
                rod(p, (math.cos(a) * 0.2, math.sin(a) * 0.2, 0), (0, 0, H * 0.4), 0.012, mat="metal", segs=4)
            p.lathe([(0.04, H * 0.4), (0.14, H * 0.55), (0.15, H * 0.7), (0.1, zn - 0.02), (0.04, zn)], mat="body", segs=10)
            for s in (-1, 1):
                limb(p, (s * 0.14, 0, zn - 0.05), (s * 0.18, -0.06, zn - H * 0.3), 0.025, mat="body")
        elif slot == "head":
            p.ball(1.0, M(loc=(0, 0, zn + hr), scale=(hr * 0.85, hr * 0.9, hr * 1.1)), mat="body", segs=(8, 5))
        else:
            for z in (H * 0.4, zn - 0.05):
                p.ball(0.03, T((0, 0, z)), mat="metal", segs=(5, 3))
            p.tube([(0.12, -0.13, H * 0.6), (0, -0.15, H * 0.5), (-0.12, -0.13, H * 0.6)], 0.003, mat="cloth", segs=3)
        return
    # machine and high tiers: legs and arms by tier, torso and head by region
    if slot == "body":
        if t == "high":  # hover base
            p.lathe([(0, 0.0), (0.22, 0.02), (0.24, 0.08), (0.12, 0.12)], mat="fit", segs=10)
            z0 = 0.15
        else:
            for s in (-1, 1):
                limb(p, (s * 0.1, 0, 0), (s * 0.11, 0, H * 0.45), 0.04, mat="metal", segs=7)
                blk(p, s * 0.1, -0.02, 0, 0.12, 0.18, 0.05, mat="metal")
            z0 = H * 0.45
        if g == "Ocean":  # teak box torso with upswept shoulder board
            blk(p, 0, 0, z0, 0.34, 0.24, zn - z0 - 0.04, mat="body")
            p.plate([(-0.24, 0), (-0.26, 0.03), (0, 0.06), (0.26, 0.03), (0.24, 0)], 0.25, T((0, 0, zn - 0.04)), mat="fit", bevel=0)
        elif g == "Gale":  # gourd-round torso
            p.ball(1.0, M(loc=(0, 0, (z0 + zn) / 2), scale=(0.2, 0.17, (zn - z0) / 2)), mat="body", segs=(10, 6))
        elif g == "Radiant":  # turned drum torso
            p.lathe([(0.1, z0), (0.2, z0 + 0.06), (0.21, (z0 + zn) / 2), (0.15, zn - 0.02), (0.05, zn)], mat="body", segs=10)
        elif e == "Industrial":
            steps(p, 0.38, 0.26, z0, 3, (zn - z0) / 3, mat="body", shrink=0.85)
        else:
            blk(p, 0, 0, z0, 0.34, 0.24, zn - z0, mat="body", b=0.3 if t == "high" else 0)
        for s in (-1, 1):
            limb(p, (s * 0.2, 0, zn - 0.08), (s * 0.26, -0.06, zn - H * 0.32), 0.03, mat="metal" if t != "high" else "fit", segs=7)
    elif slot == "head":
        if g == "Ocean":
            blk(p, 0, 0, zn + 0.01, 0.2, 0.17, J(p, 0.17, 0.1), mat="body")
            for s in (-1, 1):
                horn(p, s * 0.1, 0, zn + 0.17, 0.08, s, mat="accent")
            eyes(p, 0.05, -0.086, zn + 0.1, 0.022, mat=lamp(p, "glass"))
        elif g == "Gale":
            p.ball(hr, T((0, 0, zn + hr)), mat="body", segs=(8, 6))
            p.cyl(hr * 0.5, 0.0, hr * J(p, 1.0, 0.15), T((0, 0, zn + hr * 1.8)), mat="fit", segs=6)
            eyes(p, hr * 0.4, -hr * 0.98, zn + hr * 1.05, hr * 0.15, mat=lamp(p, "glass"))
        elif g == "Radiant":
            p.ball(hr, T((0, 0, zn + hr)), mat="body", segs=(8, 6))
            dome(p, hr * 0.8, zn + hr * 1.6, mat="fit", segs=8)
            eyes(p, hr * 0.38, -hr * 0.98, zn + hr * 1.05, hr * 0.14, mat=lamp(p, "glass"))
        else:
            if t == "high":
                p.ball(1.0, M(loc=(0, 0, zn + hr), scale=(hr * 1.3, hr * 1.1, hr)), mat="body", segs=(10, 6))
                p.box((hr * 1.8, 0.004, hr * 0.5), T((0, -hr * 1.1, zn + hr)), mat=lamp(p, "glass"), bevel=0)
            else:
                blk(p, 0, 0, zn + 0.02, 0.2, 0.18, J(p, 0.18, 0.1), mat="body")
                eyes(p, 0.05, -0.091, zn + 0.12, 0.02, mat=lamp(p, "glass"))
    else:  # mechanism by tier, region mark
        if t == "high":
            p.ring(0.23, 0.006, T((0, 0, 0.1)), mat=lamp(p), segs=10)
            p.ring(J(p, 0.22, 0.08), 0.006, T((0, 0, H * 0.55)), mat=lamp(p), segs=10)
        elif e == "Steampunk":
            gear(p, J(p, 0.07, 0.15), T((0.04, -0.2, H * 0.62)) @ M(rot=(90, 0, 0)))
            p.box((0.1, 0.012, 0.05), T((0, 0.26, H * 0.65)), mat="brass", bevel=0)  # winding key
        elif e == "Wasteland":
            p.box((0.1, 0.004, 0.08), M(loc=(0.05, -0.2, H * 0.55), rot=(0, 10, 0)), mat="cloth", bevel=0)
            rod(p, (0.06, 0, zn + 0.17), (0.1, 0.02, zn + 0.35), 0.004, mat="metal", segs=3)
        else:
            disk(p, (0, -0.13, H * 0.68), 0.04, 0.006, "y", "accent", segs=8)
        if g == "Gale":
            pegs(p, 0.18, (H * 0.45 + zn) / 2, 4, 0.08)
        elif g == "Radiant":
            petals(p, 0.2, zn - 0.08, 6, 0.04, tilt=70)
        elif g == "Ocean":
            lash(p, 0.12, H * 0.45 if t != "high" else 0.12, 0.04, M(scale=(1.5, 1.1, 1)), segs=6)
        elif t == "high":
            fins(p, 0.18, H * 0.45, zn - 0.05, 2)


# ================================================================ Doll (carried, ~0.25 m)


def doll(p, slot):
    e, g = p.era, p.region
    H = F(p, 0.26, 0.1)
    zn = H * 0.68
    hr = H * 0.15
    t = tier(e)
    skin = pick(p, "wood" if g != "Radiant" else "cloth", "metal", "body")
    if slot == "body":
        if g == "Ocean":  # sarong: straight wrapped skirt
            p.lathe([(H * 0.13, 0), (H * 0.14, H * 0.3), (H * 0.11, zn - 0.01), (H * 0.04, zn)], mat=pick(p, "cloth", "body"), segs=8)
        elif g == "Gale":  # slim carved body on a disc foot
            p.cyl(H * 0.12, H * 0.12, H * 0.03, mat=skin, segs=8)
            p.lathe([(H * 0.06, H * 0.03), (H * 0.09, H * 0.25), (H * 0.07, zn - 0.01), (H * 0.03, zn)], mat=skin, segs=8)
        elif g == "Radiant":  # wide petal skirt
            p.lathe([(H * 0.2, 0), (H * 0.15, H * 0.15), (H * 0.08, H * 0.35), (H * 0.08, zn - 0.01), (H * 0.04, zn)], mat=pick(p, "cloth", "body"), segs=8)
        elif e == "Industrial":  # tin soldier on a stepped stand
            steps(p, H * 0.3, H * 0.3, 0, 2, H * 0.025, mat="fit", shrink=0.8)
            blk(p, 0, 0, H * 0.05, H * 0.18, H * 0.11, zn - H * 0.05, mat="body")
        elif t == "high":
            p.ball(1.0, M(loc=(0, 0, H * 0.3), scale=(H * 0.3, H * 0.33, H * 0.28)), mat="body", segs=(10, 6))
        else:
            p.lathe([(H * 0.16, 0), (H * 0.18, H * 0.2), (H * 0.12, zn - 0.01), (H * 0.04, zn)], mat="body" if t != "hand" else "cloth", segs=8)
        if not (g == "Metropolis" and t == "high"):
            for s in (-1, 1):
                limb(p, (s * H * 0.09, 0, zn - H * 0.05), (s * H * 0.16, -H * 0.04, zn - H * 0.28), H * 0.03, mat=skin)
    elif slot == "head":
        if g == "Metropolis" and t == "high":
            p.ball(H * 0.22, T((0, -H * 0.2, H * 0.62)), mat="body", segs=(10, 6))
            eyes(p, H * 0.06, -H * 0.415, H * 0.65, H * 0.03, mat=lamp(p, "rubber"))
            return
        z = zn + (H * 0.08 if g == "Gale" else 0)
        if g == "Gale":
            p.cyl(H * 0.03, H * 0.03, H * 0.08, T((0, 0, zn)), mat=skin, segs=6)
        p.ball(hr, T((0, 0, z + hr)), mat=skin, segs=(8, 5))
        eyes(p, hr * 0.38, -hr * 0.98, z + hr * 1.05, hr * 0.12, mat=lamp(p, "rubber"))
    else:  # headdress and region trim, mechanism by tier
        z = zn + (H * 0.08 if g == "Gale" else 0)
        if g == "Ocean":
            for s in (-1, 1):
                horn(p, s * hr * 0.6, 0, z + hr * 1.8, hr * 0.9, s, mat="accent")
            p.band(H * 0.13, H * 0.2, h=H * 0.04)
        elif g == "Gale":
            for k in range(3):
                p.ring(H * 0.045, H * 0.008, T((0, 0, zn + H * 0.015 + k * H * 0.025)), mat="accent", segs=6)  # bead collars
            zig(p, H * 0.09, H * 0.12, H * 0.06, 6)
        elif g == "Radiant":
            dome(p, hr * 0.6, z + hr * 1.8, mat="fit", segs=6)
            petals(p, H * 0.15, H * 0.02, 5, H * 0.04, tilt=70)
        elif e == "Industrial":
            rod(p, (H * 0.12, -0.01, zn - H * 0.25), (H * 0.12, -0.01, zn + H * J(p, 0.25, 0.1)), H * 0.012, mat="wood_dark", segs=4)
            p.cyl(hr * 0.7, hr * 0.8, hr * 1.2, T((0, 0, zn + hr * 1.6)), mat="rubber", segs=8)
        elif t == "high":
            fins(p, H * 0.12, H * 0.62, H * 0.8, 2, T((0, -H * 0.2, 0)))
        else:
            p.ball(1.0, M(loc=(0, hr * 0.15, zn + hr * 1.25), scale=(hr * 1.1, hr * 1.1, hr * 0.8)), mat="wood_dark", segs=(8, 5))
        if t == "machine" and g != "Metropolis":  # winding key in the back
            p.box((H * 0.12, 0.004, H * 0.06), T((0, H * 0.2, H * 0.45)), mat="metal", bevel=0)
        elif e == "Steampunk":
            gear(p, H * 0.06, T((0, -H * 0.18, H * 0.3)) @ M(rot=(90, 0, 0)), mat="copper")


# ================================================================ Idol (scene, with plinth)


def idol(p, slot):
    e, g = p.era, p.region
    t = tier(e)
    Hp, Hf = F(p, 0.35, 0.1), F(p, 1.0, 0.08)
    z0 = Hp
    zn = z0 + Hf * 0.75
    hr = Hf * 0.12
    fmat = pick(p, "wood" if g in ("Ocean", "Gale") else "stone", "metal", "body")
    if slot == "body":
        if g == "Ocean":  # teak plinth and a carved post figure
            blk(p, 0, 0, 0, 0.6, 0.5, Hp, mat="body", b=0.05)
            p.cyl(0.15, 0.13, Hf * 0.75, T((0, 0, z0)), mat=fmat, segs=8)
            for s in (-1, 1):
                limb(p, (s * 0.13, 0, zn - 0.1), (s * 0.06, -0.14, z0 + Hf * 0.4), 0.035, mat=fmat)
        elif g == "Gale":  # stepped mud plinth, tall slim figure
            steps(p, 0.7, 0.6, 0, 3, Hp / 3, mat="clay" if t == "hand" else "body", shrink=0.8)
            p.lathe([(0.1, z0), (0.13, z0 + Hf * 0.4), (0.1, zn - 0.03), (0.04, zn)], mat=fmat, segs=8)
        elif g == "Radiant":  # lotus plinth, seated figure
            p.lathe([(0, 0), (0.35, 0), (0.33, Hp * 0.3), (0.22, Hp * 0.6), (0.36, Hp), (0, Hp)], mat="body", segs=10)
            blk(p, 0, 0.02, z0, 0.42, 0.34, Hf * 0.22, mat=fmat, b=0.2)
            p.lathe([(0.14, z0 + Hf * 0.2), (0.17, z0 + Hf * 0.4), (0.13, zn - 0.03), (0.05, zn)], mat=fmat, segs=8)
        else:
            if e == "Industrial":
                steps(p, 0.7, 0.6, 0, 3, Hp / 3, mat="body", shrink=0.85)
            elif t == "high":
                p.lathe([(0, 0), (0.4, 0), (0.38, Hp * 0.6), (0.3, Hp), (0, Hp)], mat="body", segs=10)
            else:
                blk(p, 0, 0, 0, 0.6, 0.5, Hp, mat="body", b=0.06)
            p.lathe([(0.17, z0), (0.16, z0 + Hf * 0.35), (0.18, z0 + Hf * 0.55), (0.12, zn - 0.03), (0.05, zn)],
                    mat=fmat if t != "high" else lamp(p, "glass"), segs=10)
    elif slot == "head":
        hm = fmat if not (t == "high" and g == "Metropolis") else lamp(p, "glass")
        if g == "Gale":  # long face
            p.ball(1.0, M(loc=(0, 0, zn + hr * 1.2), scale=(hr * 0.8, hr * 0.75, hr * 1.6)), mat=hm, segs=(8, 5))
            eyes(p, hr * 0.3, -hr * 0.72, zn + hr * 1.4, hr * 0.12, mat=lamp(p, "bone"))
        elif g == "Ocean":
            blk(p, 0, 0, zn, hr * 1.9, hr * 1.6, hr * 2.0, mat=hm, b=0.15)
            eyes(p, hr * 0.45, -hr * 0.82, zn + hr * 1.2, hr * 0.2, mat=lamp(p, "bone"))
            p.box((hr * 0.9, 0.01, hr * 0.15), T((0, -hr * 0.81, zn + hr * 0.5)), mat="accent", bevel=0)
        else:
            p.ball(hr, T((0, 0, zn + hr)), mat=hm, segs=(8, 6))
            eyes(p, hr * 0.35, -hr * 0.98, zn + hr * 1.05, hr * 0.12, mat=lamp(p, "rubber"))
            if g == "Radiant":
                dome(p, hr * 0.55, zn + hr * 1.75, mat="fit", segs=6)
            elif e == "Industrial":
                p.lathe([(hr * 1.2, zn + hr * 1.1), (hr * 1.0, zn + hr * 1.6), (0, zn + hr * J(p, 2.0, 0.08))], mat="metal", segs=8)
    else:  # canopy, halo or pegs; mechanism by tier
        if g == "Ocean":  # saddle canopy on two posts
            top = zn + hr * 2.6
            for s in (-1, 1):
                p.cyl(0.025, 0.025, top - Hp, T((s * 0.27, 0.2, Hp)), mat=pick(p, "bamboo", "metal", "fit"), segs=5)
            p.plate([(-0.42, 0), (-0.46, 0.06), (0, 0.22), (0.46, 0.06), (0.42, 0)], 0.5, T((0, 0, top)), mat=pick(p, "rattan", "fit"), bevel=0)
            for s in (-1, 1):
                horn(p, s * 0.45, 0, top + 0.05, 0.14, s, mat="accent")
        elif g == "Gale":
            pegs(p, 0.12, z0 + Hf * 0.4, 4, 0.14)
            pegs(p, 0.36, Hp * 0.4, 6, 0.12)
            zig(p, 0.12, z0 + Hf * 0.2, 0.06, 8)
        elif g == "Radiant":
            p.ring(hr * 2.2, 0.012, T((0, 0.06, zn + hr * 1.1)) @ M(rot=(90, 0, 0)), mat=lamp(p, "fit"), segs=12)
            petals(p, 0.3, Hp - 0.06, 8, 0.06, tilt=60)
        else:
            if e == "Industrial":
                p.box((0.4, 0.006, 0.06), T((0, -0.31, Hp * 0.5)), mat="accent", bevel=0)
            elif e == "Steampunk":
                for s in (-1, 1):
                    p.cyl(0.04, 0.04, Hp * 0.8, T((s * 0.33, -0.2, 0)), mat="copper", segs=8)
                    p.ball(0.04, T((s * 0.33, -0.2, Hp * 0.8 + 0.03)), mat=lamp(p), segs=(6, 4))
            elif t == "high":
                p.ring(0.33, 0.006, T((0, 0, Hp * J(p, 0.5, 0.3))), mat=lamp(p), segs=12)
                fins(p, 0.38, 0.0, Hp * 0.9, 4)
            elif e == "Wasteland":
                p.box((0.3, 0.004, 0.2), M(loc=(0, -0.255, Hp * 0.5), rot=(0, J(p, 5, 1), 0)), mat="cloth", bevel=0)
            else:
                p.ring(hr * 2.0, 0.01, T((0, 0.08, zn + hr * 1.1)) @ M(rot=(90, 0, 0)), mat="accent", segs=10)
        if t == "machine" and g != "Metropolis":  # cast-metal offering lamps at the plinth front
            for s in (-1, 1):
                p.lathe([(0, 0), (0.03, 0.01), (0.035, 0.04)], T((s * 0.18, -0.2, Hp)), mat="metal", segs=6)
                p.ball(0.012, T((s * 0.18, -0.2, Hp + 0.05)), mat=lamp(p, "accent"), segs=(4, 3))


# ================================================================ Mask (carried; on its chin, face -Y)


def mask(p, slot):
    e, g = p.era, p.region
    t = tier(e)
    W, H = F(p, 0.17, 0.08), F(p, 0.22, 0.08)
    if g == "Ocean":
        H = H * 1.15  # long oval
    elif g == "Gale":
        W, H = W * 0.85, H * 1.3
    elif g == "Radiant":
        W = H * 0.95  # round
    zc = H * 0.5
    face = pick(p, "wood" if g != "Radiant" else "paint", "metal", "body")
    if slot == "body":
        if g == "Metropolis" and t == "high":
            p.ring(W * 0.5, 0.008, T((0, 0, zc)) @ M(rot=(90, 0, 0), scale=(1, H / W, 1)), mat="fit", segs=12)
            p.box((W * 0.9, 0.003, H * 0.85), T((0, 0, zc)), mat=lamp(p, "glass"), bevel=0)
        elif g == "Metropolis" and e == "Industrial":
            steps(p, W, W * 0.3, 0, 3, H / 3, T((0, 0.02, 0)), mat="body", shrink=0.85)
        else:
            p.ball(1.0, M(loc=(0, 0.03, zc), scale=(W * 0.5, W * 0.25, H * 0.5)), mat=face, segs=(10, 6))
    elif slot == "head":  # features: carved (hand), lenses and rivets (machine), light slits (high)
        y = -W * 0.22
        if t == "high":
            p.box((W * 0.6, 0.004, H * 0.05), T((0, y - 0.01, zc + H * 0.1)), mat=lamp(p), bevel=0)
            p.box((W * 0.05, 0.004, H * J(p, 0.25, 0.15)), T((0, y - 0.01, zc - H * 0.1)), mat=lamp(p), bevel=0)
        elif t == "machine":
            eyes(p, W * 0.2, y - 0.004, zc + H * 0.1, W * 0.11, mat=lamp(p, "glass"))
            p.cyl(W * 0.12, W * 0.1, W * J(p, 0.18, 0.2), T((0, y, zc - H * 0.2)) @ M(rot=(90, 0, 0)), mat="metal", segs=8)
        else:
            eyes(p, W * 0.19, y - 0.006, zc + H * 0.1, W * J(p, 0.08, 0.2), mat="rubber")
            p.plate([(0, H * 0.05), (W * 0.05, -H * 0.08), (-W * 0.05, -H * 0.08)], W * 0.08, T((0, y - 0.01, zc)), mat=face, bevel=0)
            p.box((W * 0.3, 0.006, H * 0.03), T((0, y - 0.006, zc - H * 0.25)), mat="accent", bevel=0)
    else:  # region crown and paint
        if g == "Ocean":
            for s in (-1, 1):
                horn(p, s * W * 0.4, 0.02, zc + H * 0.35, W * 0.4, s, mat="accent")
                p.box((W * 0.08, 0.004, H * 0.3), M(loc=(s * W * 0.32, -W * 0.18, zc - H * 0.1), rot=(0, s * 15, 0)), mat="fit", bevel=0)
        elif g == "Gale":
            for i in range(5):
                p.box((W * 0.14, 0.003, H * 0.06), M(loc=(0, -W * 0.25, zc - H * 0.05 - i * H * 0.07), rot=(0, 30 if i % 2 else -30, 0)), mat=("accent", "fit")[i % 2], bevel=0)
            for i in range(5):
                a = -0.7 + i * 0.35
                p.cyl(0.006, 0.004, W * 0.25, M(loc=(math.sin(a) * W * 0.45, 0.03, zc + math.cos(a) * H * 0.48), rot=(0, math.degrees(a), 0)), mat="fit", segs=4, bevel=0)
        elif g == "Radiant":
            dome(p, W * 0.18, zc + H * 0.46, T((0, 0.02, 0)), mat="fit", segs=8)
            for i in range(7):
                a = -1.2 + i * 0.4
                p.ball(W * 0.05, M(loc=(math.sin(a) * W * 0.52, 0.03, zc + math.cos(a) * H * 0.52), rot=(0, math.degrees(a), 0), scale=(0.45, 0.8, 1.4)), mat="accent", segs=(5, 3))
        else:
            if e == "Steampunk":
                gear(p, W * 0.12, T((W * 0.22, -W * 0.24, zc + H * 0.32)) @ M(rot=(90, 0, 0)), mat="copper")
            elif t == "high":
                fins(p, W * 0.45, zc - H * 0.2, zc + H * 0.2, 2, M(scale=(1, 0.3, 1)))
            elif t == "hand":  # half-mask on a holding stick
                rod(p, (W * 0.45, 0, zc), (W * 0.6, 0, 0.0), 0.004, mat="accent", segs=4)
        if t == "machine" and g != "Metropolis":
            for i in range(6):
                a = i * TAU / 6
                p.ball(0.005, T((math.cos(a) * W * 0.42, -W * 0.12, zc + math.sin(a) * H * 0.42)), mat="metal", segs=(4, 3))
        if g != "Metropolis" or t == "machine":  # tie cord
            p.tube([(-W * 0.48, 0.04, zc), (0, 0.1, zc + H * J(p, 0.1, 0.5)), (W * 0.48, 0.04, zc)], 0.004, mat="grip", segs=3)


for _g in REGIONS:
    regional("Automaton", _g)(automaton)
    regional("Doll", _g)(doll)
    regional("Idol", _g)(idol)
    regional("Mask", _g)(mask)
