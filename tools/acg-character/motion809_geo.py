"""Resize the actual indexed weapon families in the fitting player."""

import base64
import json
import numpy as np
from motion809_size import resize
from motion794_mobile import group
from motion807_stage import dumps

TAGS = (
    446,
    499,
    510,
    516,
    529,
    530,
    546,
    548,
    572,
    585,
    601,
    605,
    609,
    612,
    613,
    618,
    619,
    627,
    628,
    633,
)


def unpack(data):
    return np.frombuffer(base64.b64decode(data), "<f4").reshape(-1, 3).astype(float)


def pack(p):
    assert np.isfinite(p).all()
    return base64.b64encode(p.astype("<f4").tobytes()).decode()


def dimensions(js):
    log = {}

    def scale(item, tag, name, key):
        p = unpack(item["position"])
        v = resize(tag, name, p)
        item["position"] = pack(v)
        log[key] = dict(
            before=np.ptp(p, axis=0).tolist(),
            after=np.ptp(v, axis=0).tolist(),
            tip=v.max(0).tolist(),
            points=len(p),
        )

    for tag in TAGS:
        i, j, g = group(js, tag)
        if tag == 446:
            for name, v in g["geometry"].items():
                for idx, s in enumerate(v["positions"]):
                    q = unpack(s)
                    p = q.copy()
                    if name in ("limbs", "upper", "lower"):
                        # Same mapping on all draw samples, preserving the nock and grip.
                        y = p[:, 1]
                        y += np.sign(y) * np.maximum(0, abs(y) - 0.08) * 0.25
                    if name in ("shaft", "tip"):
                        p[:, 2] += 0.18 * np.maximum(0, p[:, 2] - 0.10)
                    v["positions"][idx] = pack(p)
                    if not idx:
                        log[f"bow/{name}"] = dict(
                            before=np.ptp(q, axis=0).tolist(),
                            after=np.ptp(p, axis=0).tolist(),
                            points=len(p),
                        )
        else:
            for k, v in g["parts"].items():
                scale(v, tag, k, f"{tag}/{k}")
        js = js[:i] + dumps(g) + js[j:]
    for key, tag in [("paired794", 613), ("shield794", 560)]:
        marker = key + "="
        i = js.index(marker) + len(marker)
        data, j = json.JSONDecoder().raw_decode(js, i)
        for k, v in data.items():
            if key == "paired794":
                for side, item in v.items():
                    scale(item, tag, k, f"paired/{k}/{side}")
            else:
                scale(v, tag, k, f"shield/{k}")
        js = js[:i] + dumps(data) + js[j:]
    return js, log
