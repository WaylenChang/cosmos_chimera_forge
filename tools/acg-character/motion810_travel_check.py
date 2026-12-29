"""Use the coupled skin screen on 809C move poses and the fitted travel output."""

from unittest.mock import patch
from motion810_travel import OUT, src, read
import motion810_heavy_check as screen
from motion810_heavy import inputs


def mounted():
    _, d, a = inputs()
    return (
        {
            r["clip"]: r
            for r in read(src.OUT / "trial.json")
            if r["folder"] == "heavy"
            and r["clip"].startswith("chr_adv_")
            and r["clip"].endswith(("_walk", "_run"))
        },
        d,
        a,
    )


if __name__ == "__main__":
    with patch.multiple(
        screen,
        inputs=mounted,
        OUT=OUT,
        samples=lambda r: list(range(0, r["frames"], 4)),
    ):
        screen.run([], "skin.json")
