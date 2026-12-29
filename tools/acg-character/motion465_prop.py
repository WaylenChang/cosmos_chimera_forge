"""Procedural flask, planted soil and time-of-flight water for motion 465."""

import numpy as np
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator

from motion429_rig import require

# Coordinates in meters. +Y is the flask axis from the bulb toward the lip.
MOUTH = 0.085
SOIL = 0.046
BED = np.array([-0.217, 0.0, 0.634])
STEM = np.array([0.082, SOIL, 0.044])
SOIL_RADIUS = 0.154
START, STOP = 57, 86
G = 9.81
STEPS = 18


class Mesh:
    def __init__(self):
        self.pos = []
        self.color = []
        self.faces = []

    def rings(self, profiles, color, n=24):
        # Traversal around the Y axis followed by height gives outward faces.
        offset = len(self.pos)
        for pos in profiles:
            y, r = pos
            for i in range(n):
                a = i * 2 * np.pi / n
                self.pos.append([r * np.cos(a), y, r * np.sin(a)])
                self.color.append(color)
        for j in range(len(profiles) - 1):
            base = offset + j * n
            for i in range(n):
                a = base + i
                b = base + (i + 1) % n
                if profiles[j][1] > 0:
                    self.faces.append([a, a + n, b])
                if profiles[j + 1][1] > 0:
                    self.faces.append([a + n, b + n, b])

    def leaf(self, center, angle, scale, shade):
        # Four stations and a raised central vein, tapered at both ends.
        basis = Rotation.from_euler("y", angle, degrees=True).as_matrix()
        s = len(self.pos)
        for i, (reach, h, width) in enumerate(
            [
                (0, 0, 0.002),
                (0.044, 0.045, 0.021),
                (0.097, 0.059, 0.028),
                (0.141, 0.046, 0.001),
            ]
        ):
            for x in [-1, 0, 1]:
                local = np.array(
                    [x * width, h + (0.006 if x == 0 and i in (1, 2) else 0), reach]
                )
                self.pos.append(center + basis @ local * scale)
                self.color.append(np.array(shade) * ({-1: 0.85, 0: 1.28, 1: 1.0}[x]))
        for level in range(3):
            for col in range(2):
                a = s + level * 3 + col
                self.faces.extend([[a, a + 3, a + 1], [a + 1, a + 3, a + 4]])

    def mesh(self):
        p, c, f = (
            np.array(self.pos),
            np.array(self.color),
            np.array(self.faces, dtype=np.int32),
        )
        require(
            p.shape == c.shape and f.min() == 0 and f.max() < len(p) < 65536, "Topology"
        )
        return p, c, f


def geometry():
    b = Mesh()
    jade = [0.045, 0.50, 0.54]
    blue = [0.038, 0.255, 0.35]
    brass = [0.92, 0.53, 0.135]
    # Open lip with a recessed dark interior. The neck follows the calibrated grip.
    b.rings(
        [
            (-0.165, 0),
            (-0.165, 0.029),
            (-0.160, 0.038),
            (-0.144, 0.046),
            (-0.125, 0.048),
            (-0.103, 0.048),
            (-0.089, 0.045),
            (-0.077, 0.038),
            (-0.065, 0.024),
            (-0.057, 0.0166),
        ],
        jade,
    )
    b.rings([(-0.057, 0.0166), (0.057, 0.0184)], blue)
    b.rings(
        [
            (0.057, 0.0184),
            (0.065, 0.0184),
            (0.073, 0.021),
            (0.085, 0.021),
            (0.085, 0.0135),
            (0.074, 0.0135),
            (0.054, 0.012),
            (0.053, 0),
        ],
        jade,
    )
    b.rings([(0.077, 0.02095), (0.078, 0.022), (0.082, 0.022), (0.083, 0.02095)], brass)
    b.rings(
        [(-0.142, 0.046), (-0.138, 0.048), (-0.134, 0.0485), (-0.130, 0.0478)], blue
    )
    b.rings(
        [(-0.134, 0.0484), (-0.133, 0.0489), (-0.131, 0.0489), (-0.130, 0.048)], brass
    )
    b.rings([(-0.098, 0.047), (-0.096, 0.048), (-0.093, 0.047), (-0.091, 0.045)], brass)
    b.rings([(-0.067, 0.026), (-0.064, 0.025), (-0.061, 0.021), (-0.060, 0.019)], brass)
    # A faceted neck supplies flat contact patches opposite each distal digit.
    # Blend the facets into the round shoulder below the grip and lip above it.
    for j, (x, y, z) in enumerate(b.pos):
        if abs(abs(y) - 0.057) < 1e-8:
            a = np.arctan2(z, x)
            r = (
                (0.016 + 0.003 * (y + 0.089) / 0.19)
                * np.cos(np.pi / 8)
                / np.cos(a % (np.pi / 4) - np.pi / 8)
            )
            b.pos[j] = [r * np.cos(a), y, r * np.sin(a)]
    p = Mesh()
    p.rings(
        [
            (0, 0),
            (0, 0.165),
            (0.021, 0.183),
            (0.042, 0.177),
            (0.046, SOIL_RADIUS),
            (0.046, 0),
        ],
        [0.215, 0.105, 0.048],
        32,
    )
    start = len(p.pos)
    p.rings(
        [(0, 0.008), (0.115, 0.006), (0.21, 0.004), (0.245, 0.001), (0.245, 0)],
        [0.16, 0.40, 0.066],
        10,
    )
    p.pos[start:] = (np.array(p.pos[start:]) + STEM).tolist()
    for i, (a, size) in enumerate(
        [
            (50, 0.92),
            (164, 0.82),
            (307, 0.65),
            (89, 0.90),
            (208, 0.56),
            (2, 0.60),
            (127, 0.55),
        ]
    ):
        p.leaf(
            STEM + np.array([0, 0.045 + 0.026 * i, 0]),
            a,
            size,
            [0.13, 0.42, 0.063] if i < 4 else [0.33, 0.63, 0.075],
        )
    return {"bottle": b.mesh(), "plant": p.mesh()}


def water(origin, rotation):
    n = len(origin)
    axis = rotation[:, :, 1]
    lip = origin + axis * MOUTH
    require(axis[START : STOP + 1, 1].max() < 0, "Flow before tip")
    # Approximate continuous jet. Advect previously emitted parcels under gravity.
    # Resample the live part of the curve so both ends move during onset and tail.
    x = np.arange(n)
    speed = 0.43 + 0.21 * np.maximum(-axis[:, 1], 0)
    velocity = axis * speed[:, None]
    length = lip[:, 1] - SOIL
    dt = (velocity[:, 1] + np.sqrt(velocity[:, 1] ** 2 + 2 * G * length)) / G
    hit = x + dt * 30
    require(np.min(np.diff(hit[START : STOP + 1])) > 0, "Parcel order")
    landing = lip + dt[:, None] * velocity
    landing[:, 1] = SOIL
    visible = (x >= START) & (x <= hit[STOP])
    wet = (x >= hit[START]) & (x <= hit[STOP])
    line = np.zeros((n, STEPS, 3))
    head = PchipInterpolator(x, lip)
    initial = PchipInterpolator(x, velocity)
    inverse = PchipInterpolator(hit[START : STOP + 1], x[START : STOP + 1])
    for i in range(n):
        if i < START:
            line[i] = lip[i]
        elif i > hit[STOP]:
            line[i] = landing[STOP]
        else:
            earliest = float(inverse(i)) if wet[i] else START
            release = np.linspace(min(i, STOP), earliest, STEPS)
            age = (i - release[:, None]) / 30
            line[i] = (
                head(release)
                + age * initial(release)
                - 0.5 * G * age**2 * np.array([0.0, 1.0, 0.0])
            )
            if wet[i]:
                require(abs(line[i, -1, 1] - SOIL) < 0.0005, "Impact plane")
                line[i, -1, 1] = SOIL
    return dict(
        line=line,
        flow_visible=visible,
        wet=wet,
        lip=lip,
        axis=axis,
        plant_origin=BED,
        release_index=[START, STOP],
        landing=landing[START : STOP + 1],
        hit_frames=hit[START : STOP + 1],
    )
