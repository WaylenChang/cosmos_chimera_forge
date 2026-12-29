"""Two unchanged 752 silhouettes with an offset eye-level graphic on a diagonal riser."""

from functools import lru_cache
import numpy as np
from motion743_props import Model, INK, STEEL, BRASS, LIGHT
from motion732_body import clone
import motion752_prop as base
from motion752_prop import (
    seat as seat,
    tilt as tilt,
    palm as palm,
    shape as shape,
    REF as REF,
)

EYEPIECE = np.array([0.023, 0.229, -0.110])


class Display(Model):
    def mesh(self):
        # The final five decorative pieces in both 752 models form the sight.
        positions = np.vstack([v for v, c, t in self.parts[-4:]])
        assert np.allclose(positions.min(0), [-0.032, 0.152, -0.11])
        assert np.allclose(positions.max(0), [0.032, 0.216, 0.211])
        elements = self.parts[-4:]
        self.parts = self.parts[:-5]
        self.box(0, 156, 11, 30, 12, 96, BRASS, 4)
        for z in (-19, 44):
            self.section(
                [(-11, 158), (10, 158), (34, 201), (13, 201)], z - 9, z + 9, STEEL
            )
            self.section(
                [(-5, 158), (4, 158), (28, 201), (19, 201)], z - 9.4, z + 9.4, INK
            )
        self.box(23, 202, 12, 29, 15, 98, BRASS, 4)
        for v, c, t in elements:
            self.parts.append((v + EYEPIECE - [0, 0.184, -0.11], c, t))
        self.barrel(23, 229, -110, -104, 24, BRASS)
        self.barrel(23, 229, -110.1, -110, 17, LIGHT)
        return super().mesh()


@lru_cache(None)
def make(style):
    assert style in ("sniper", "marksman")
    return clone(base.make.__wrapped__, Model=Display)(style)


def geometry(k):
    return make(k.split("_")[2] if k.startswith("chr_") else k)[0]
