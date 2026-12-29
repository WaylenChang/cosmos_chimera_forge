"""Retest upper arm to torso contacts after changing shoulder and arm paths."""

from motion506_depth import localize, BASE, CLIP, prop
import json

if __name__ == "__main__":
    out = BASE / "motion506/body"
    result = {CLIP: localize(out, CLIP), prop.CLIP: localize(out, prop.CLIP)}
    (out.parent / "recheck.json").write_text(
        json.dumps(result, indent=2), encoding="utf8"
    )
