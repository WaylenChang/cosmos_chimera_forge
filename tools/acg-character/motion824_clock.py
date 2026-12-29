"""824 compact event clock shared by skin, attachments and secondary props."""

import numpy as np


def phase(t, events, cut, profile):
    """Map output ticks to source ticks. Duplicate hits share one timing pulse."""
    t = np.asarray(t, dtype=float)
    out = t.copy()
    hits = sorted(set(events))
    start = cut + 1
    stop = profile.get("end", float("inf")) - 1
    for i, hit in enumerate(hits):
        if not start < hit < stop:
            continue
        left = max(start, (hits[i - 1] + hit) / 2) if i else start
        right = min(stop, (hit + hits[i + 1]) / 2) if i + 1 < len(hits) else stop
        # A compact delay on either side gives more travel in the last
        # approach tick and less on release. Value and two derivatives vanish
        # at every junction. Shrinking the window also shrinks its amplitude.
        for delta, span, gain in (
            (hit - t, hit - left, profile["drive"]),
            (t - hit, right - hit, profile["brake"]),
        ):
            assert 0 <= gain <= 0.45
            width = min(3.0, span)
            x = np.clip(delta / width, 0, 1)
            out -= gain * width * 0.235 * (4 * x * (1 - x)) ** 3
    if "airborne" in profile:
        # Overlapping C2 pulses end before the hit window and begin after
        # the common jump. Keep the support, firing and impact clocks intact.
        for center, amplitude in enumerate(profile["airborne"], start=22):
            out += amplitude * np.maximum(0, 1 - ((t - center) / 2) ** 2) ** 3
    return out


def _continuous(q):
    signs = np.where(np.sum(q[1:] * q[:-1], axis=1) < 0, -1.0, 1.0)
    return q * np.r_[1.0, np.cumprod(signs)][:, None]


def _sample(src, grid, rotation=False):
    """Local cubic Hermite with shortest-arc neighbours and exact fixed keys."""
    data = np.asarray(src, dtype=float)
    if rotation:
        data = _continuous(data)
    out = data.copy()
    mask = grid != np.arange(len(grid))
    i = np.floor(grid[mask]).astype(int)
    u = (grid[mask] - i).reshape((-1,) + (1,) * (data.ndim - 1))
    a, b, c, d = [data[np.clip(i + j, 0, len(data) - 1)] for j in (-1, 0, 1, 2)]
    out[mask] = b + 0.5 * u * (
        (c - a) + u * ((2 * a - 5 * b + 4 * c - d) + u * (3 * (b - c) + d - a))
    )
    if rotation:
        out[mask] /= np.linalg.norm(out[mask], axis=1, keepdims=True)
        assert np.max(np.abs(np.linalg.norm(out, axis=1) - 1)) < 2e-5
    assert np.isfinite(out).all()
    return out


def _props(track, grid):
    updated = []
    if isinstance(track, list):
        steps = grid(len(track))
        for field in ("p", "q", "draw", "ap", "aq", "visible"):
            src = np.array([row[field] for row in track])
            values = (
                src[np.rint(steps).astype(int)]
                if field == "visible"
                else _sample(src, steps, field in ("q", "aq"))
            )
            for row, val in zip(track, values.tolist(), strict=True):
                row[field] = val
            updated.append(field)
        return updated

    def pose(src):
        v = np.asarray(src)
        steps = grid(len(v))
        assert v.shape[1] == 7
        return np.c_[_sample(v[:, :3], steps), _sample(v[:, 3:], steps, True)]

    if "pose" in track:
        track["pose"] = pose(track["pose"])
        updated.append("pose")
    for name, part in track.get("parts", {}).items():
        for field, src in part.items():
            if field == "radius":
                continue
            if field == "pose":
                values = pose(src)
            elif field == "nodes":
                values = _sample(src, grid(len(src)))
            elif field == "show":
                values = np.asarray(src)[np.rint(grid(len(src))).astype(int)]
            else:
                raise ValueError((name, field))
            part[field] = values.tolist()
            updated.append(name + "." + field)
    return updated


def retime(s, k, q, binary, profile):
    """Append resampled channels, preserving original inputs and marker metadata."""
    if not profile or not (profile.get("drive") or profile.get("airborne")):
        return None
    clip = s.clips[k]
    events = clip.get("extras", {}).get("events30", [])
    if not events:
        return None
    end = round(q["time"][-1] * 30)
    cut = s.routes.get(k, {}).get("tick", 0)
    settings = dict(profile, end=end)

    def grid(count):
        rate, rem = divmod(count - 1, end)
        assert not rem and rate in (1, 4, 8), (k, count, end)
        ticks = np.arange(count) / rate
        mapped = phase(ticks, events, cut, settings) * rate
        assert np.all(np.diff(mapped) > 0) and mapped[-1] == count - 1
        return mapped

    samples = len(q["time"])
    steps = grid(samples)
    changes = []
    for channel in clip["channels"]:
        target = channel["target"]
        n = s.d["nodes"][target["node"]]["name"]
        sampler = clip["samplers"][channel["sampler"]]
        assert sampler["input"] == clip["samplers"][0]["input"]
        assert sampler.get("interpolation", "LINEAR") == "LINEAR"
        old = s.a(sampler["output"])
        rotation = target["path"] == "rotation"
        if rotation:
            key = n
        else:
            assert target["path"] == "translation"
            key = {"Hips": "hip", "Root": "root"}.get(n, "offset" + n)
        source = q.get(key, old)
        assert len(source) == samples and old.shape == source.shape
        if np.array_equal(source, old) and np.all(old == old[0]):
            continue
        values = _sample(source, steps, rotation)
        data = np.ascontiguousarray(values, dtype="<f4")
        if np.array_equal(data, old):
            continue
        s.d["bufferViews"].append(
            dict(buffer=0, byteOffset=len(binary), byteLength=data.nbytes)
        )
        binary.extend(data.tobytes())
        sampler["output"] = len(s.d["accessors"])
        s.d["accessors"].append(
            dict(
                bufferView=len(s.d["bufferViews"]) - 1,
                componentType=5126,
                type="VEC4" if rotation else "VEC3",
                count=samples,
            )
        )
        changes.append(n)
    props = _props(s.track(k), grid)
    speeds = np.diff(steps)
    return dict(
        changes=sorted(set(changes)),
        events=events,
        cut=cut,
        profile=settings,
        end=end,
        props=props,
        samples=samples,
        min_rate=float(speeds.min()),
        max_rate=float(speeds.max()),
    )
