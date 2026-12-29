"""Check prior static review points against the actual final triangle surfaces."""

from hashlib import sha256
from motion757_body import OUT, BASE, json, b, prop, patch, np
import motion610_events as ev
from motion429_hands import read, SRC


def main():
    _, d, a = read(SRC / "amemori_sumiha.glb")
    B = b.profile(d, a)
    assert B["LeftHand"][0, 3] > 0 > B["RightHand"][0, 3]
    old = json.loads((BASE / "motion742/body/events.json").read_bytes())
    new = json.loads((OUT / "body/events.json").read_bytes())
    cover = json.loads((OUT / "skin.json").read_bytes())
    result = {}
    with patch.object(ev, "prop", prop):
        for k in b.CLIPS:
            src = OUT / "body" / f"{k}_{4 * max(b.KEY[k]) + 1}.npz"
            digest = sha256(src.read_bytes()).hexdigest()
            assert digest == cover[k]["sha256"]
            assert not cover[k]["tool_crossings"] and not cover[k]["limb_crossings"]
            q = dict(np.load(src))
            i = b.EVENT[k] * 4
            old_world = np.asarray(old[k]["contact"]["point_m"])
            marker = np.asarray(new[k]["contact"]["point_m"])
            act = q["origin"][i] + q["rotation"][i] @ np.asarray(
                new[k]["contact"]["local_m"]
            )
            assert np.allclose(act, new[k]["contact"]["face_point_m"])
            dist = ev.target_distance(k, q, old_world)[i]
            p = prop.geometry(k)[0]
            world = p @ q["rotation"][i].T + q["origin"][i]
            head = world[p[:, 1] > 0.38]
            floor = head[head[:, 1] <= 0.012]
            extents = [head.min(0).tolist(), head.max(0).tolist()]
            result[k] = dict(
                sha256=digest,
                positive_x="actor left",
                original=old_world.tolist(),
                marker=marker.tolist(),
                actual=act.tolist(),
                shift=(marker - old_world).tolist(),
                distance_to_old_mm=1000 * dist,
                old_within_review_band=bool(dist <= 0.012),
                old_within_contact_limit=bool(dist <= 0.004),
                head_bounds=extents,
                low_vertex_bounds=[floor.min(0).tolist(), floor.max(0).tolist()]
                if len(floor)
                else None,
            )
            print(k, round(1000 * dist, 2), marker.round(4), len(floor), flush=True)
    (OUT / "markers.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
