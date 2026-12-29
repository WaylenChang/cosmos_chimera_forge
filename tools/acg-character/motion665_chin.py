"""Check the chin at f3, f4 and f5 in the original, corrected and mounted traces."""

import numpy as np
from motion665_study import capture, setup, dense
from motion665_repair import candidate, CLIP
from motion665_views import render

if __name__ == "__main__":
    doc, arr, src, _, _ = setup()
    orig, new = candidate(doc, arr)
    live, _ = capture(doc, arr, CLIP, 445)
    combined = {"time": np.arange(9) / 30}
    for k in new:
        if k != "time":
            combined[k] = np.vstack([z[k][3:6] for z in (orig, new, live)])
    render(
        doc,
        src,
        arr,
        CLIP,
        "",
        dense(combined),
        list(range(9)),
        "chin.jpg",
        comparison=True,
    )
