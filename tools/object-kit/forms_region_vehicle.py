"""Four-planet forms of the vehicles (cosmos_chimera everyday-objects.md#四星球形體, Q-A38 batch 4, vehicles).

Cart, Sled, Boat, Minecart, SteamCar, Airship, Wheelbarrow and Palanquin for Ocean, Gale, Radiant and Metropolis in
all 8 eras. Slots and frames are forms_vehicle.py's (body / running / power / rack / top; travel along +X, side
faces -Y, origin on the ground under the middle; a boat's origin is its waterline, an airship's the ground under its
gondola; per-era L x W x H tables reused). Draft animals and bearers stay outside the kit: hand-made eras keep
shafts, yokes or carrying poles at the +X end as the shared forms do, so P3-17 hitches the beast the same way.
Glow: form era only, through forms_region_machine.engine and small accents.

Each region keeps one body and swaps running gear and power by tier (hand-made: wooden wheels, runners, sails,
shafts, poles; machine: iron wheels or tyres and an engine; high-tech: hover pads and a coil or rune engine):
- Ocean: bamboo cart under a horned saddle hood, upswept bamboo sledge, outrigger canoe with a crab-claw sail,
  slatted bamboo tub, crab-claw sail cart, giant kite over a raft, bamboo barrow, saddle-roofed litter.
- Gale: round wicker cart on disc wheels, hide dune sled with peg rails, painted pirogue with a pole, wicker basket
  tub, hide-sailed wind cart, gourd-shaped hot-air balloon, wicker barrow, hide chair on poles.
- Radiant: bullock cart with a domed hood and a curved yoke, sledge under a dome canopy, long houseboat with a domed
  cabin, brass-banded tub, temple-car chariot, domed lantern balloon, brass barrow, domed doli.
- Metropolis by era: wagon, box sled, skiff, iron tub, land yacht / car, balloon / dirigible, barrow, sedan chair.
"""
import math

from mathutils import Matrix

from forms_furniture import wheel
from forms_machine import sack
from forms_region_machine import engine, pick, tier
from forms_region_pilot import dome, fins, horn, lash, pegs, petals, steps, zig
from forms_tools import rod
from forms_vehicle import (AIRSHIP, BOAT, CART, MINECART, PALANQUIN, SLED, STEAMCAR, WB, bales, envelope, hull,
                           lines, runners, shafts, tyres)
from kit_forms import F, J, regional
from kit_lib import M, REGIONS

T = Matrix.Translation
TAU = math.tau


def frame(p, table):
    _, l, w, h = table[p.era]
    return l * F(p, 1, 0.07), w * F(p, 1, 0.06), h * F(p, 1, 0.06)


def running(p, xs, W, r):
    """Wheels by tier on the given axles; returns the deck height they carry."""
    t = tier(p.era)
    ys = (-W / 2 - 0.05, W / 2 + 0.05)
    if t == "hand":
        rim = {"Ocean": "bamboo", "Gale": "wood", "Radiant": "wood_dark", "Metropolis": "iron"}[p.region]
        for x in xs:
            for y in ys:
                if p.region == "Gale":  # solid disc wheels
                    p.cyl(r, r, 0.08, T((x, y, r)) @ M(rot=(90, 0, 0)) @ T((0, 0, -0.04)), mat="wood", segs=10)
                else:
                    wheel(p, r, (x, y, r), rim=rim, hub="wood", spokes=6 if p.region != "Radiant" else 8)
            rod(p, (x, ys[0], r), (x, ys[1], r), r * 0.08, mat="wood", segs=6)
        return r + 0.12
    if t == "machine":
        tyres(p, xs, ys, r * 0.8, 0.15, hub="metal")
        return r * 0.8 + 0.15
    for x in xs:  # hover pads
        for y in (-W * 0.35, W * 0.35):
            p.cyl(0.18, 0.22, 0.08, T((x, y, 0.2)), mat="fit", segs=8)
            p.ring(0.16, 0.012, T((x, y, 0.19)), mat="glow", segs=8)
    return 0.4


def hood(p, L, W, z):
    """The region's cover over a bed: horned saddle, rounded wicker, onion dome, box or deco steps."""
    g = p.region
    if g == "Ocean":
        p.plate([(-W * 0.6, 0), (-W * 0.65, W * 0.15), (0, W * 0.45), (W * 0.65, W * 0.15), (W * 0.6, 0)], L, T((0, 0, z)) @ M(rot=(0, 0, 90)),
                mat=pick(p, "rattan", "fit", "fit"), bevel=0)
        for s in (-1, 1):
            horn(p, s * L * 0.5, 0, z + W * 0.4, 0.2, s, mat="accent")
    elif g == "Gale":
        p.cyl(W * 0.5, W * 0.5, L * 0.8, T((-L * 0.4, 0, z)) @ M(rot=(0, 90, 0)), mat=pick(p, "hide", "cloth", "fit"), segs=10, cap=False)
        zig(p, W * 0.5, 0, 0.08, 10, T((-L * 0.4, 0, z)) @ M(rot=(0, 90, 0)))
    elif g == "Radiant":
        p.box((L * 0.6, W, 0.05), T((0, 0, z)), mat="body", bevel=0)
        dome(p, W * 0.45, z + 0.03, mat="fit", segs=10)
    else:
        if p.era == "Industrial":
            steps(p, L * 0.6, W, z, 3, 0.1, mat="fit", shrink=0.8)
        else:
            p.box((L * 0.7, W, 0.04), M(loc=(0, 0, z + 0.2), rot=(J(p, 4, 1), 0, 0)), mat=pick(p, "cloth", "body", "fit"), bevel=0)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rod(p, (sx * L * 0.33, sy * W * 0.45, z - 0.3), (sx * L * 0.33, sy * W * 0.45, z + 0.2), 0.015, mat="metal", segs=4)


def tow(p, L, W, z, s=0.6):
    """Shafts for a beast in hand-made eras, an engine at the front otherwise."""
    if tier(p.era) == "hand":
        if p.region == "Radiant":  # single pole with a curved yoke
            rod(p, (L / 2, 0, z), (L / 2 + 1.4, 0, z - 0.05), 0.04, mat="wood", segs=5)
            p.tube([(L / 2 + 1.3, -W * 0.45, z + 0.1), (L / 2 + 1.3, 0, z - 0.05), (L / 2 + 1.3, W * 0.45, z + 0.1)], 0.04, mat="wood", segs=5)
        else:
            shafts(p, L / 2, J(p, 1.4, 0.08), W, z, mat=pick(p, "bamboo" if p.region == "Ocean" else "wood"))
    else:
        engine(p, L * 0.38, 0, z, s)


# ================================================================ Cart


def cart(p, slot):
    g = p.region
    L, W, H = frame(p, CART)
    L, W = max(L, 1.8), max(W, 1.0)
    r = 0.4
    if slot == "body":
        zb = r + 0.12 if tier(p.era) == "hand" else 0.47 if tier(p.era) == "machine" else 0.4
        if g == "Gale":  # round wicker basket body
            p.lathe([(0, 0), (W * 0.45, 0.02), (W * 0.52, 0.35), (W * 0.5, 0.4)], T((0, 0, zb)) @ M(scale=(L / W * 0.85, 1, 1)), mat=pick(p, "rattan", "body"), segs=10)
        else:
            p.box((L, W, 0.06), T((0, 0, zb)), mat="body", bevel=0)
            for y in (-W / 2, W / 2):
                p.box((L, 0.04, 0.28), T((0, y, zb + 0.16)), mat="body", bevel=0)
            if g == "Radiant":
                petals(p, 0.06, zb + 0.2, 4, 0.05, T((L / 2, -W / 2, 0)) @ M(rot=(90, 0, 0)), tilt=0)
    elif slot == "running":
        running(p, (0.0,) if g in ("Ocean", "Radiant") and tier(p.era) == "hand" else (-L * 0.3, L * 0.3), W, r)
    elif slot == "power":
        tow(p, L, W, r + 0.12)
    elif slot == "rack":
        bales(p, -L * 0.35, L * 0.3, 0, r + 0.12, 3, r=0.23, mat="cloth")
    else:
        hood(p, L * 0.85, W, r + 0.12 + 0.75)
        if g == "Gale":
            pegs(p, 0.05, r + 0.3, 4, 0.15, T((-L / 2, 0, 0)))


# ================================================================ Sled


def sled(p, slot):
    g, t = p.region, tier(p.era)
    L, W, H = frame(p, SLED)
    z = 0.22 if t != "high" else 0.4
    if slot == "body":
        p.box((L * 0.85, W * 0.9, 0.04), T((-L * 0.05, 0, z)), mat=pick(p, {"Ocean": "bamboo", "Gale": "hide", "Radiant": "wood_dark", "Metropolis": "wood"}[g], "body", "body"), bevel=0)
        if g == "Gale":  # peg rails
            for y in (-W * 0.45, W * 0.45):
                rod(p, (-L * 0.45, y, z + 0.15), (L * 0.35, y, z + 0.15), 0.02, mat="wood", segs=4)
                for i in range(4):
                    rod(p, (-L * 0.4 + i * L * 0.24, y, z), (-L * 0.4 + i * L * 0.24, y * 1.15, z + 0.2), 0.015, mat="fit", segs=4)
    elif slot == "running":
        if t == "high":
            running(p, (-L * 0.25, L * 0.25), W, 0.3)
        else:
            mat = pick(p, "bamboo" if g == "Ocean" else "wood", "metal")
            runners(p, L, W, mat=mat, up=0.45 if g == "Ocean" else 0.25)
            for x in (-L * 0.3, L * 0.25):
                for y in (-W * 0.42, W * 0.42):
                    rod(p, (x, y, 0.04), (x, y, z), 0.02, mat=mat, segs=4)
    elif slot == "power":
        if t == "hand":
            p.tube([(L * 0.5, -W * 0.3, 0.2), (L * 0.5 + J(p, 0.9, 0.1), 0, 0.5), (L * 0.5, W * 0.3, 0.2)], 0.012,
                   mat="rattan" if g == "Ocean" else "rope", segs=3)
        else:
            engine(p, -L * 0.35, 0, z + 0.02, 0.5)
    elif slot == "rack":
        bales(p, -L * 0.1, L * 0.3, 0, z + 0.02, 2, r=0.2, mat="cloth")
    else:
        if g == "Ocean":
            for s in (-1, 1):
                horn(p, L * 0.5, s * W * 0.42, 0.45, 0.2, 1, mat="accent")
            lash(p, 0.03, 0.15, 0.04, T((L * 0.25, W * 0.42, 0)), segs=5)
        elif g == "Radiant":
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rod(p, (sx * L * 0.2 - L * 0.1, sy * W * 0.4, z), (sx * L * 0.2 - L * 0.1, sy * W * 0.4, z + 0.9), 0.015, mat="wood", segs=4)
            dome(p, W * 0.45, z + 0.9, T((-L * 0.1, 0, 0)), mat="fit", segs=8)
        elif g == "Metropolis":
            hood(p, L * 0.5, W, z + 0.6) if t != "hand" else p.box((L * 0.3, W * 0.9, 0.5), T((-L * 0.3, 0, z + 0.25)), mat="body", bevel=0)
        else:
            zig(p, W * 0.3, z + 0.05, 0.06, 6, M(scale=(L / W, 1, 1)))


# ================================================================ Boat (origin at the waterline)


def boat(p, slot):
    g, t = p.region, tier(p.era)
    L, W, H = frame(p, BOAT)
    L, W = max(L, 2.8), max(W, 0.8)
    if slot == "body":
        if g == "Ocean":  # slim canoe hull
            hull(p, L, W * 0.55, 0.25, mat="body", sheer=0.2)
        elif g == "Gale":  # flat painted pirogue
            hull(p, L, W * 0.7, 0.2, mat="body", sheer=0.18, flat=True)
        elif g == "Radiant":  # long houseboat hull, upturned ends
            hull(p, L * 1.05, W, 0.3, mat="body", sheer=0.3)
        else:
            hull(p, L, W * 0.85, 0.3, mat="body", sheer=0.25)
    elif slot == "running":
        if g == "Ocean":  # outrigger float on two booms
            rod(p, (-L * 0.35, -W * 1.2, 0.05), (L * 0.35, -W * 1.2, 0.05), 0.07, mat=pick(p, "bamboo", "metal", "fit"), segs=6)
            for x in (-L * 0.2, L * 0.2):
                rod(p, (x, 0, 0.25), (x, -W * 1.2, 0.08), 0.03, mat="bamboo", segs=4)
        elif t == "high":  # hydrofoils
            for x in (-L * 0.3, L * 0.3):
                p.box((0.1, W * 1.2, 0.03), T((x, 0, -0.45)), mat="fit", bevel=0)
                for s in (-1, 1):
                    rod(p, (x, s * W * 0.5, -0.45), (x, s * W * 0.3, 0.1), 0.02, mat="fit", segs=4)
        else:
            p.box((L * 0.7, W * 0.5, 0.02), T((0, 0, 0.12)), mat="wood_dark", bevel=0)
    elif slot == "power":
        if t == "hand":
            if g in ("Ocean", "Metropolis"):  # mast and sail
                rod(p, (0, 0, 0.1), (0, 0, H if H > 1.5 else 2.2), 0.04, mat=pick(p, "bamboo", "wood"), segs=5)
                if g == "Ocean":  # crab-claw sail
                    p.plate([(0, 0), (0.6, 1.2), (0.0, 2.0), (-0.3, 1.0)], 0.01, T((0.05, 0, 0.3)) @ M(rot=(0, 0, 0)), mat="cloth", bevel=0)
                else:
                    p.plate([(0, 0), (1.0, 0), (0, 1.5)], 0.01, T((0.05, 0, 0.5)), mat="cloth", bevel=0)
            else:  # pole or paddle
                rod(p, (-L * 0.3, -W * 0.3, 0.2), (-L * 0.1, W * 0.4, J(p, 2.0, 0.1)), 0.025, mat="wood", segs=5)
        else:
            engine(p, -L * 0.38, 0, 0.12, 0.5)
    elif slot == "rack":
        bales(p, -L * 0.1, L * 0.25, 0, 0.12, 2, r=0.18, mat="cloth")
    else:
        if g == "Ocean":
            for s in (-1, 1):
                horn(p, s * L * 0.48, 0, 0.3, 0.25, s, mat="accent")
        elif g == "Gale":
            zig(p, W * 0.36, 0.15, 0.08, 10, M(scale=(L / W * 1.4, 1, 1)))
        elif g == "Radiant":  # domed cabin of matting
            p.cyl(W * 0.45, W * 0.45, L * 0.4, T((-L * 0.25, 0, 0.35)) @ M(rot=(0, 90, 0)), mat=pick(p, "rattan", "fit", "fit"), segs=10, cap=False)
            dome(p, W * 0.25, 0.35 + W * 0.45, T((-L * 0.05, 0, 0)), mat="fit", segs=8)
        else:
            if t == "high":
                fins(p, W * 0.3, 0.2, 0.6, 2, T((-L * 0.2, 0, 0)))
            else:
                p.box((L * 0.3, W * 0.6, 0.4), T((-L * 0.2, 0, 0.4)), mat="body", bevel=0)


# ================================================================ Minecart


def minecart(p, slot):
    g, t = p.region, tier(p.era)
    L, W, H = frame(p, MINECART)
    r = 0.15
    z = r + 0.05 if t != "high" else 0.35
    if slot == "body":
        if g == "Gale":  # wicker basket tub
            p.lathe([(0, 0), (W * 0.45, 0.05), (W * 0.52, 0.42), (W * 0.5, 0.45)], T((0, 0, z)) @ M(scale=(L / W, 1, 1)), mat=pick(p, "rattan", "body"), segs=10)
        elif g == "Ocean":  # slatted bamboo tub
            p.box((L * 0.85, W * 0.85, 0.06), T((0, 0, z + 0.03)), mat="body", bevel=0)
            for i in range(5):
                y = -W * 0.45 + i * W * 0.225
                p.cyl(0.03, 0.03, 0.45, T((L * 0.45, y, z)), mat=pick(p, "bamboo", "metal", "fit"), segs=5)
                p.cyl(0.03, 0.03, 0.45, T((-L * 0.45, y, z)), mat=pick(p, "bamboo", "metal", "fit"), segs=5)
            for y in (-W * 0.47, W * 0.47):
                p.box((L * 0.95, 0.04, 0.45), T((0, y, z + 0.27)), mat="body", bevel=0)
        else:
            p.box((L * 0.85, W * 0.85, 0.06), T((0, 0, z + 0.03)), mat="body", bevel=0)
            for y in (-W * 0.47, W * 0.47):
                p.box((L * 0.95, 0.04, 0.45), M(loc=(0, y, z + 0.27), rot=(math.copysign(8, y), 0, 0)), mat="body", bevel=0)
            for x in (-L * 0.47, L * 0.47):
                p.box((0.04, W * 0.95, 0.45), T((x, 0, z + 0.27)), mat="body", bevel=0)
    elif slot == "running":
        if t == "high":
            running(p, (-L * 0.25, L * 0.25), W, 0.2)
        else:
            rim = pick(p, "wood", "iron")
            for x in (-L * 0.3, L * 0.3):
                for y in (-W * 0.42, W * 0.42):
                    p.cyl(r, r, 0.05, T((x, y, r)) @ M(rot=(90, 0, 0)) @ T((0, 0, -0.025)), mat=rim, segs=10)
                rod(p, (x, -W * 0.42, r), (x, W * 0.42, r), 0.02, mat="iron", segs=5)
    elif slot == "power":
        if t == "hand":
            p.tube([(L * 0.48, 0, z + 0.2), (L * 0.6, 0, z + 0.15), (L * 0.68, 0, z + J(p, 0.1, 0.5))], 0.012, mat="rope", segs=4)
        else:
            engine(p, L * 0.7, 0, 0.0, 0.4)
    elif slot == "rack":
        p.ball(1.0, M(loc=(0, 0, z + 0.4), scale=(L * 0.42, W * 0.4, J(p, 0.18, 0.2))), mat="stone_dark", segs=(8, 5), noise=0.06)
    else:
        if g == "Radiant":
            for x in (-L * 0.3, L * 0.3):
                p.box((0.04, W, 0.04), T((x, 0, z + 0.48)), mat="brass", bevel=0)
            petals(p, 0.06, z + 0.25, 5, 0.04, T((L * 0.48, 0, 0)) @ M(rot=(0, 90, 0)), tilt=0)
        elif g == "Ocean":
            lash(p, W * 0.48, z + 0.3, 0.05, M(scale=(L / W, 1, 1)), segs=8)
        elif g == "Gale":
            pegs(p, W * 0.5, z + 0.3, 4, 0.12, M(scale=(L / W, 1, 1)))
        else:
            if p.era == "Industrial":
                steps(p, L * 0.3, 0.02, z + 0.1, 3, 0.08, T((0, -W * 0.5, 0)), mat="fit")
            else:
                p.box((0.05, 0.02, 0.2), T((L * 0.3, -W * 0.5, z + 0.25)), mat="metal", bevel=0)


# ================================================================ SteamCar (self-propelled)


def steam_car(p, slot):
    g, t = p.region, tier(p.era)
    L, W, H = frame(p, STEAMCAR)
    L, W = max(L, 2.2), max(W, 1.2)
    if slot == "body":
        zb = 0.5 if t != "high" else 0.45
        if g == "Radiant" and t == "hand":  # temple-car chariot: stacked platforms
            steps(p, L * 0.8, W, zb, 3, 0.12, mat="body", shrink=0.85)
        elif g == "Gale":
            p.ball(1.0, M(loc=(0, 0, zb + 0.25), scale=(L * 0.48, W * 0.5, 0.35)), mat="body", segs=(12, 6))
        else:
            p.box((L, W, 0.25), T((0, 0, zb + 0.12)), mat="body", bevel=0.1 if t == "high" else 0)
            if g == "Ocean":
                for s in (-1, 1):
                    horn(p, s * L * 0.5, 0, zb + 0.25, 0.2, s, mat="accent")
    elif slot == "running":
        running(p, (-L * 0.32, L * 0.32), W, 0.38)
    elif slot == "power":
        if t == "hand":  # sail, or a tow pole for the chariot
            if g == "Radiant":
                rod(p, (L / 2, 0, 0.5), (L / 2 + 1.5, 0, 0.3), 0.04, mat="wood", segs=5)
                p.tube([(L / 2 + 1.5, -0.4, 0.3), (L / 2 + 1.5, 0.4, 0.3)], 0.02, mat="rope", segs=3)
            else:
                rod(p, (L * 0.1, 0, 0.6), (L * 0.1, 0, H if H > 2 else 2.4), 0.04, mat=pick(p, "bamboo" if g == "Ocean" else "wood"), segs=5)
                if g == "Ocean":
                    p.plate([(0, 0), (0.7, 1.0), (0.0, 1.8), (-0.3, 0.9)], 0.01, T((L * 0.12, 0, 0.8)), mat="cloth", bevel=0)
                else:
                    p.plate([(0, 0), (1.0, 0), (0, 1.5)], 0.01, T((L * 0.12, 0, 0.8)), mat="hide" if g == "Gale" else "cloth", bevel=0)
        else:
            engine(p, L * 0.3, 0, 0.75, 0.5)
    elif slot == "rack":  # seats
        for x in (-L * 0.25, 0.0):
            p.box((0.35, W * 0.7, 0.08), T((x, 0, 0.8)), mat="grip", bevel=0)
            p.box((0.06, W * 0.7, 0.35), T((x - 0.17, 0, 0.98)), mat="grip", bevel=0)
    else:
        if g == "Radiant":
            dome(p, W * 0.4, 1.4 if t == "hand" else 1.3, T((-L * 0.1, 0, 0)), mat="fit", segs=10)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rod(p, (-L * 0.1 + sx * W * 0.35, sy * W * 0.35, 0.8), (-L * 0.1 + sx * W * 0.35, sy * W * 0.35, 1.4), 0.025, mat="wood", segs=4)
        elif g == "Gale":
            pegs(p, W * 0.45, 0.75, 6, 0.15, M(scale=(L / W, 1, 1)))
        elif g == "Ocean":
            hood(p, L * 0.4, W * 0.8, 1.3) if t != "hand" else lash(p, 0.045, 1.2, 0.08, T((L * 0.1, 0, 0)), segs=5)
        else:
            if t == "high":
                fins(p, 0.2, 0.6, 1.0, 2, T((-L * 0.4, 0, 0)))
            else:
                hood(p, L * 0.4, W * 0.9, 1.3)


# ================================================================ Airship (origin on the ground under the gondola)


def airship(p, slot):
    g, t = p.region, tier(p.era)
    L, W, H = frame(p, AIRSHIP)
    H = max(H, 3.2)
    zb = 1.3
    if t == "hand":
        if g == "Ocean":  # giant kite flown over a raft
            if slot == "body":
                for i in range(5):
                    y = -0.6 + 0.3 * i
                    rod(p, (-1.0, y, 0.05), (1.0, y, 0.05), 0.05, mat="bamboo", segs=6)
            elif slot == "running":
                for x in (-0.8, 0.8):
                    rod(p, (x, -0.7, 0.12), (x, 0.7, 0.12), 0.03, mat="bamboo", segs=5)
            elif slot == "power":
                lines(p, [(0, 0, 0.1)], [(0.6, 0, H * 0.75)])
            elif slot == "rack":
                bales(p, -0.6, 0.2, 0, 0.1, 2, r=0.18)
            else:  # kite with a curved bow and tail
                m = T((0.6, 0, H * 0.8)) @ M(rot=(0, -20, 0))
                p.plate([(-0.9, 0), (0, -0.6), (0.9, 0), (0, 0.9)], 0.01, m @ M(rot=(90, 0, 0)), mat="cloth", bevel=0)
                horn(p, 0.6, 0, H * 0.8 + 0.6, 0.35, 1, mat="accent")
            return
        # hot-air balloons: Gale gourd shape, Radiant domed lantern, Metropolis plain
        R = H * 0.24
        if slot == "body":  # basket
            p.lathe([(0, 0), (0.45, 0.02), (0.5, 0.6), (0.52, 0.65)], mat=pick(p, "rattan" if g != "Radiant" else "wood"), segs=10)
        elif slot == "running":
            lines(p, [(math.cos(a) * 0.5, math.sin(a) * 0.5, 0.65) for a in (0.4, 2.0, 3.5, 5.1)],
                  [(math.cos(a) * R * 0.5, math.sin(a) * R * 0.5, zb + 0.6) for a in (0.4, 2.0, 3.5, 5.1)])
        elif slot == "power":  # burner
            p.cyl(0.12, 0.1, 0.2, T((0, 0, zb + 0.4)), mat="clay" if g == "Gale" else "metal", segs=6)
            p.ball(0.08, T((0, 0, zb + 0.65)), mat="glow", segs=(5, 3))
        elif slot == "rack":
            sack(p, 0.55, 0.0, 0.15, 0.3)
        else:
            if g == "Gale":  # gourd: a lower bulb and an upper bulb
                p.lathe([(R * 0.3, zb + 0.6), (R * 0.9, zb + 0.6 + R * 0.6), (R * 0.65, zb + 0.6 + R * 1.3), (R * 0.75, zb + 0.6 + R * 1.7), (0, zb + 0.6 + R * 2.2)], mat="hide", segs=12)
                zig(p, R * 0.66, zb + 0.6 + R * 1.3, R * 0.2, 12)
            elif g == "Radiant":
                envelope(p, R, 0, zb + 0.6, mat="cloth", segs=12, round_=True)
                dome(p, R * 0.5, zb + 0.6 + R * 1.9, mat="fit", segs=10)
            else:
                envelope(p, R, 0, zb + 0.6, mat="cloth", segs=12, round_=True)
        return
    # machine / high: dirigible with a region gondola
    Lx = max(L, 3.0)
    R = H * 0.18
    ze = H - R
    if slot == "body":  # gondola
        if g == "Ocean":
            hull(p, Lx * 0.5, 0.6, 0.2, mat="body", z=zb, sheer=0.2)
        elif g == "Gale":
            p.ball(1.0, M(loc=(0, 0, zb + 0.2), scale=(Lx * 0.22, 0.4, 0.3)), mat="body", segs=(10, 6))
        elif g == "Radiant":
            p.box((Lx * 0.4, 0.7, 0.4), T((0, 0, zb + 0.2)), mat="body", bevel=0)
            dome(p, 0.25, zb + 0.4, mat="fit", segs=8)
        else:
            if p.era == "Industrial":
                steps(p, Lx * 0.45, 0.7, zb, 3, 0.15, mat="body")
            else:
                p.box((Lx * 0.45, 0.7, 0.45), T((0, 0, zb + 0.22)), mat="body", bevel=0.2 if t == "high" else 0)
    elif slot == "running":  # rigging to the envelope, landing legs
        lines(p, [(sx * Lx * 0.18, sy * 0.3, zb + 0.4) for sx in (-1, 1) for sy in (-1, 1)],
              [(sx * Lx * 0.25, sy * R * 0.6, ze - R * 0.8) for sx in (-1, 1) for sy in (-1, 1)], mat="metal" if t == "high" else "rope")
        for sx in (-1, 1):
            rod(p, (sx * Lx * 0.15, 0, zb), (sx * Lx * 0.2, 0, 0.0), 0.03, mat="metal", segs=4)
    elif slot == "power":
        engine(p, -Lx * 0.28, 0, zb, 0.4)
        rod(p, (-Lx * 0.28, -0.4, zb + 0.3), (-Lx * 0.28, -0.6, zb + 0.3), 0.02, mat="metal", segs=4)
        for k in range(3):
            a = k * 120
            p.box((0.04, 0.02, 0.45), T((-Lx * 0.28, -0.62, zb + 0.3)) @ M(rot=(0, a, 0)) @ T((0, 0, 0.2)), mat="fit", bevel=0)
    elif slot == "rack":
        bales(p, -0.1, 0.5, 0, zb + 0.3, 2, r=0.14)
    else:  # envelope
        envelope(p, R, Lx * 1.3, ze, mat=pick(p, "cloth", "cloth", "fit"), segs=12)
        if g == "Ocean":
            horn(p, Lx * 0.62, 0, ze, R * 0.6, 1, mat="accent")
        elif g == "Gale":
            zig(p, R * 1.0, 0, R * 0.3, 12, T((0, 0, ze)) @ M(rot=(0, 90, 0)))
        elif g == "Radiant":
            petals(p, R * 0.5, 0, 6, R * 0.3, T((-Lx * 0.6, 0, ze)) @ M(rot=(0, -90, 0)), tilt=40)
        else:
            fins(p, R * 0.3, ze - R * 0.6, ze + R * 0.6, 3, T((-Lx * 0.55, 0, 0)), depth=R * 0.5)


# ================================================================ Wheelbarrow


def wheelbarrow(p, slot):
    g, t = p.region, tier(p.era)
    L, W, H = frame(p, WB)
    L, W = max(L, 1.2), max(W, 0.55)
    r = 0.2
    z = 0.32
    if slot == "body":  # tub toward the wheel (+X)
        if g == "Gale":
            p.lathe([(0, 0), (W * 0.45, 0.02), (W * 0.5, 0.3)], T((L * 0.05, 0, z)) @ M(scale=(1.4, 1, 1)), mat=pick(p, "rattan", "body"), segs=10)
        elif g == "Radiant":
            p.lathe([(0, 0), (W * 0.42, 0.04), (W * 0.48, 0.25), (W * 0.45, 0.28)], T((L * 0.05, 0, z)) @ M(scale=(1.3, 1, 1)), mat=pick(p, "brass", "body"), segs=10)
        else:
            p.box((L * 0.5, W * 0.8, 0.04), T((L * 0.05, 0, z)), mat="body", bevel=0)
            for y in (-W * 0.4, W * 0.4):
                p.box((L * 0.5, 0.03, 0.25), M(loc=(L * 0.05, y, z + 0.13), rot=(math.copysign(10, y), 0, 0)), mat="body", bevel=0)
            p.box((0.03, W * 0.8, 0.25), T((L * 0.3, 0, z + 0.13)), mat="body", bevel=0)
    elif slot == "running":
        x = L * 0.42
        if t == "high":
            p.cyl(0.18, 0.22, 0.08, T((x, 0, 0.12)), mat="fit", segs=8)
            p.ring(0.16, 0.012, T((x, 0, 0.11)), mat="glow", segs=8)
        elif t == "machine":
            tyres(p, (x,), (0.0,), r, 0.1, hub="metal")
        else:
            wheel(p, r, (x, 0, r), rim=pick(p, "bamboo" if g == "Ocean" else "wood"), hub="wood", spokes=6)
        for s in (-1, 1):
            rod(p, (x, s * 0.08, r), (L * 0.1, s * W * 0.35, z), 0.025, mat="wood" if t == "hand" else "metal", segs=4)
    elif slot == "power":  # handles and legs
        for s in (-1, 1):
            rod(p, (L * 0.1, s * W * 0.35, z), (-L * 0.5, s * W * 0.4, z + 0.25), 0.025, mat=pick(p, "bamboo" if g == "Ocean" else "wood", "metal", "fit"), segs=5)
            rod(p, (-L * 0.15, s * W * 0.35, z), (-L * 0.2, s * W * 0.35, 0.0), 0.02, mat="wood" if t == "hand" else "metal", segs=4)
        if t == "high":
            p.ring(0.06, 0.01, T((-L * 0.4, 0, z + 0.2)), mat="glow", segs=6)
    elif slot == "rack":
        sack(p, L * 0.05, 0, 0.18, 0.3) if g != "Ocean" else bales(p, -L * 0.1, L * 0.2, 0, z, 2, r=0.14)
    else:
        if g == "Ocean":
            for s in (-1, 1):
                horn(p, -L * 0.5, s * W * 0.4, z + 0.25, 0.1, -1, mat="accent")
        elif g == "Gale":
            zig(p, W * 0.5, z + 0.2, 0.06, 8, T((L * 0.05, 0, 0)) @ M(scale=(1.4, 1, 1)))
        elif g == "Radiant":
            petals(p, W * 0.48, z + 0.25, 6, 0.04, T((L * 0.05, 0, 0)) @ M(scale=(1.3, 1, 1)), tilt=60)
        elif p.era == "Industrial":
            steps(p, 0.2, W * 0.6, z - 0.04, 2, 0.02, T((L * 0.05, 0, 0)), mat="fit")
        else:
            p.box((L * 0.2, 0.004, 0.08), T((L * 0.05, -W * 0.42, z + 0.12)), mat="accent", bevel=0)


# ================================================================ Palanquin


def palanquin(p, slot):
    g, t = p.region, tier(p.era)
    L, W, H = frame(p, PALANQUIN)
    L, W = max(L, 1.6), max(W, 0.9)
    zc = 0.6 if t == "hand" else 0.45
    cw = min(L * 0.45, 1.1)
    if slot == "body":  # the chair box
        if g == "Gale":  # hide-slung chair
            p.box((cw, W * 0.8, 0.08), T((0, 0, zc)), mat="body", bevel=0)
            p.tube([(cw / 2, -W * 0.4, zc + 0.6), (0, -W * 0.4, zc + 0.1), (-cw / 2, -W * 0.4, zc + 0.6)], 0.02, mat="hide", segs=4)
            p.box((0.06, W * 0.8, 0.6), T((-cw / 2, 0, zc + 0.3)), mat="hide", bevel=0)
        else:
            p.box((cw, W * 0.8, 0.08), T((0, 0, zc)), mat="body", bevel=0)
            for y in (-W * 0.4, W * 0.4):
                p.box((cw, 0.04, 0.35), T((0, y, zc + 0.2)), mat="body", bevel=0)
            p.box((0.05, W * 0.8, 0.8), T((-cw / 2, 0, zc + 0.4)), mat="body", bevel=0)
    elif slot == "running":
        if t == "hand":  # carrying poles
            for y in (-W * 0.48, W * 0.48):
                rod(p, (-L / 2, y, zc + 0.15), (L / 2, y, zc + 0.15), 0.035, mat=pick(p, "bamboo" if g == "Ocean" else "wood"), segs=6)
        else:
            running(p, (0.0,), W, 0.45) if t == "machine" else running(p, (-cw * 0.3, cw * 0.3), W, 0.3)
    elif slot == "power":
        if t == "hand":
            for x in (-L / 2, L / 2):
                p.ball(0.04, T((x, -W * 0.48, zc + 0.15)), mat="accent", segs=(5, 3))
                p.ball(0.04, T((x, W * 0.48, zc + 0.15)), mat="accent", segs=(5, 3))
        elif t == "machine":  # rickshaw shafts for a puller
            shafts(p, cw / 2, J(p, 1.2, 0.08), W, zc + 0.05, mat="metal", yoke=True)
        else:
            engine(p, -cw * 0.8, 0, 0.1, 0.4)
    elif slot == "rack":  # cushion
        p.box((cw * 0.8, W * 0.7, 0.1), T((0, 0, zc + 0.09)), mat="cloth", bevel=0.3)
    else:
        top = zc + 1.0
        if g == "Ocean":
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rod(p, (sx * cw * 0.45, sy * W * 0.4, zc), (sx * cw * 0.45, sy * W * 0.4, top), 0.02, mat="bamboo", segs=4)
            p.plate([(-W * 0.6, 0), (-W * 0.65, 0.1), (0, 0.35), (W * 0.65, 0.1), (W * 0.6, 0)], cw * 1.2, T((0, 0, top)) @ M(rot=(0, 0, 90)), mat=pick(p, "rattan", "fit", "fit"), bevel=0)
            for s in (-1, 1):
                horn(p, s * cw * 0.6, 0, top + 0.3, 0.15, s, mat="accent")
        elif g == "Gale":
            p.box((cw * 1.1, W * 0.9, 0.03), T((0, 0, top)), mat="cloth", bevel=0)
            for i in range(4):
                p.cyl(0.02, 0.0, 0.15, T((-cw * 0.45 + i * cw * 0.3, 0, top)), mat="fit", segs=4)
            zig(p, W * 0.46, top - 0.1, 0.08, 8, M(scale=(cw / W * 1.2, 1, 1)))
        elif g == "Radiant":
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rod(p, (sx * cw * 0.45, sy * W * 0.4, zc), (sx * cw * 0.45, sy * W * 0.4, top), 0.025, mat="wood_dark", segs=4)
            dome(p, W * 0.48, top, mat="fit", segs=10)
            petals(p, W * 0.48, top - 0.02, 8, 0.05, tilt=70)
        else:
            if p.era == "Industrial":
                p.cyl(W * 0.45, W * 0.45, cw, T((-cw / 2, 0, zc + 0.5)) @ M(rot=(0, 90, 0)), mat="cloth", segs=10, cap=False)
            elif t == "high":
                p.ball(1.0, M(loc=(0, 0, zc + 0.6), scale=(cw * 0.55, W * 0.5, 0.6)), mat="glass", segs=(10, 6))
            else:
                p.box((cw * 1.05, W * 0.85, 0.05), T((0, 0, top)), mat="body", bevel=0)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        rod(p, (sx * cw * 0.45, sy * W * 0.4, zc), (sx * cw * 0.45, sy * W * 0.4, top), 0.02, mat="metal", segs=4)


for _g in REGIONS:
    regional("Cart", _g)(cart)
    regional("Sled", _g)(sled)
    regional("Boat", _g)(boat)
    regional("Minecart", _g)(minecart)
    regional("SteamCar", _g)(steam_car)
    regional("Airship", _g)(airship)
    regional("Wheelbarrow", _g)(wheelbarrow)
    regional("Palanquin", _g)(palanquin)
