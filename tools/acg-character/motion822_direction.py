"""Recheck the inherited event map including the 821E wheel cut."""

from motion822_stage import OUT, STAGE, TAG, base, c, read, digest, patch
import motion815_verify as paths


def check():
    wheel = read(base.OUT / "wheel.json")

    def inputs(path):
        if path.name in ("sources.json", "trial.json"):
            rows = read(c.src.OUT / path.name)
            if path.name == "trial.json":
                for row in rows:
                    if row["clip"] in wheel:
                        assert row["clip"].startswith("chr_atk_dual_flurry_start")
                        row.update(
                            frames=wheel[row["clip"]]["ticks"],
                            events=wheel[row["clip"]]["events"],
                            event=wheel[row["clip"]]["events"][0],
                        )
            return rows
        return read(path)

    def pin(path):
        return digest(c.src.HOME / path.relative_to(OUT.parent))

    with patch.multiple(paths, OUT=OUT, STAGE=STAGE, TAG=TAG, read=inputs, digest=pin):
        paths.check()
    result = read(OUT / "directions.json")
    print(
        "Events", len(result["events"]), result["directionFlags"], result["floorFlags"]
    )
    assert not result["directionFlags"] and not result["floorFlags"]


if __name__ == "__main__":
    check()
