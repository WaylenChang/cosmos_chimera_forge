"""Run established surface, clearance and edge tests on the new solution only."""

from unittest.mock import patch
import sys
from hashlib import sha256
import json
from motion781_body import OUT, setup, prop, K, contact, np
import motion620_verify as verify
import motion741_metrics as metrics


def main():
    d, a, c, controls = setup()
    q = dict(np.load(OUT / "body" / f"{K}_133.npz"))
    coarse = dict(np.load(OUT / "body" / f"{K}_34.npz"))
    assert all(np.array_equal(v[::4], coarse[b]) for b, v in q.items())
    with patch.multiple(
        verify, OUT=OUT / "body", CLIPS=(K,), KEY={K: controls}, prop=prop
    ):
        with patch.object(sys, "argv", ["views"]):
            verify.views(K, *verify.setup(K))
        verify.audit(K, *verify.setup(K))
    if "audit" in sys.argv:
        return
    with patch.multiple(
        metrics, OUT=OUT, setup=lambda: (d, a), contact=contact, prop=prop
    ):
        metrics.run()
    digest = sha256((OUT / "body" / f"{K}_133.npz").read_bytes()).hexdigest()
    (OUT / "hash.json").write_text(
        json.dumps(dict(clip=K, sha256=digest, mesh=prop.model(K).PIN))
    )


if __name__ == "__main__":
    main()
