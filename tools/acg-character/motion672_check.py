"""Inspect independently against 667 bind and live weight configuration."""

import json
import numpy as np
from motion672_audit import setup, compare, analyze, OUT, CLIP
from motion665_repair import audit
import motion614_check as check
import motion614_view as view
from motion672_body import mount
from motion672_audit import STAGE


def main():
    doc, arr, src, _, _ = setup()
    q = dict(np.load(OUT / f"body/{CLIP}_133.npz"))
    compare(doc, arr, q, "672")
    # Redirect read-only trajectory access to this working copy.
    check.OUT = OUT / "body"
    view.OUT = check.OUT
    mode = "ranged_arc"
    view.view(mode)
    result = analyze(doc, arr, src, q, "672")
    print(result, flush=True)
    (OUT / "672.json").write_text(json.dumps(result, indent=1))
    for mode2, act in [("raw", arr), ("viewer", src)]:
        result[mode2 + "_crossings"] = audit(doc, arr, act, q)
        print(mode2, str(result[mode2 + "_crossings"])[:200], flush=True)
        (OUT / "672.json").write_text(json.dumps(result, indent=1))
    script = (STAGE / "studio.js").read_text(encoding="utf8")
    after = mount(script)
    assert after == mount(after)
    result["validation"] = check.inspect(mode)
    (OUT / "672.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
