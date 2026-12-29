"""Check independent completed receipts, not an active browser or monitor."""

import json
import os
from unittest.mock import patch
from motion813_stage import TAG, HOME, OUT, read, write
import motion812_evidence
from motion813_brake import compare


REQUIRED = {
    "walk": ["adv_sword_2h_walk"],
    "雙持閃避與衝刺": ["adv_dual_roll", "atk_dash_r_short", "atk_dash_l_short"],
    "重錘側翻": ["adv_axe_hammer_2h_roll"],
    "軍旗衝刺": ["adv_banner_2h_run", "atk_banner_2h_dash"],
    "大劍架勢與撥擋": [
        "def_sword_2h_guard",
        "def_sword_2h_block",
        "def_sword_2h_parry",
    ],
    "雙持輪斬落地": ["atk_dual_flurry_short"],
    "持武煞停": ["adv_sword_2h_run", "adv_sword_2h_idle", "adv_sword_2h_crouch"],
}


def split_frame(raw, i):
    prev, frame = raw[i - 1 : i + 1]
    times = [prev["stamp"], *frame["timing810"], frame["stamp"]]
    assert times == sorted(times)
    return dict(
        tick=i,
        clip=frame["clip"],
        phase=frame["phase"],
        **{
            name: round(b - a, 3)
            for name, a, b in zip(
                ["dispatch", "sample", "pending", "commit", "render"],
                times[:-1],
                times[1:],
                strict=True,
            )
        },
    )


def summary():
    batch = OUT / os.environ.get("BATCH813", "timing")
    result = OUT if batch.name == "timing" else batch
    assert "Worker exited successfully" in (batch / "review.log").read_text("utf8")
    rows = read(batch / "review.json")
    assert len(rows) == 8
    assert len({row["task"] for row in rows}) == 8 and all(
        row["tag"] == TAG for row in rows
    )
    ordered = 0
    rates = 0
    stalls = 0
    signals = 0
    failures = 0
    stamps = []
    table = []
    for row in rows:
        if row["task"] == "audit:brake":
            compare("812f/check-1798380314010", TAG + "/" + row["receipt"], result)
            continue
        with patch.multiple(motion812_evidence, HOME=HOME):
            assert motion812_evidence.timing(TAG, row) == row["screen"]
        data = read(OUT / row["receipt"] / "data.json")
        assert all(len(r["done810"]) == 3 for r in data["raw"])
        assert row["errors"] == [0, 0, 0]
        raw = data["raw"][:727]
        assert {"chr_" + k for k in REQUIRED[row["task"]]} <= {r["clip"] for r in raw}
        assert not read(OUT / row["receipt"] / "errors.json")
        if TAG == "813d":
            assert type(data["overlap"]) is int and data["overlap"] >= 0
        alarms = data["alarms"]
        assert alarms["armed"] > 0 and alarms["fired"] > 0
        signals += alarms["fired"]
        failures += alarms["fallback"]
        c, w = row["cold"], row["warm"]
        assert c["ordered"] and w["ordered"]
        for part in [c, w]:
            assert part["pass"] == (
                part["dt"] >= 20
                and 30 <= part["fps"] < 30.09
                and max(part["entry"], part["end"]) < 1000 / 30
                and part["end"] - part["entry"] <= 1
            )
        assert row["continuous"] == (c["pass"] and w["pass"] and c["late"] == 0)
        ordered += 726
        rates += int(c["pass"] and w["pass"])
        stalls += c["late"]
        stamps.append(
            dict(
                name=row["task"],
                receipt=row["receipt"],
                pulse=alarms,
                extra_before_display_callback=data.get("overlap"),
                breakdown=[
                    split_frame(raw, i)
                    for i in sorted({1, *row["screen"]["cold"]["late"]})
                ],
                late=row["screen"]["cold"]["late"],
                debt=[c["entry"], c["peak"], c["end"]],
            )
        )
        label = row["task"] if row["task"] != "walk" else "Greatsword walk"
        table.append(
            f"| {label} | {row['load'] * 0.001:.2f} | {c['fps']:.5f} | {w['fps']:.5f} | {c['first']:.2f} | {c['p95']:.2f} | {c['worst']:.2f} | {c['late']} | {c['peak']:.2f} / {c['end']:.3f} | {row['cpu']['median']} |"
        )
    assert ordered == 5082
    report = dict(
        ordered=ordered,
        passes=rates,
        continuous=sum(row.get("continuous", False) for row in rows),
        warm_late=sum(row["warm"]["late"] for row in rows if "warm" in row),
        late=stalls,
        wakes=signals,
        fallbacks=failures,
        details=stamps,
    )
    print(json.dumps({k: v for k, v in report.items() if k != "details"}))
    print("\n".join(table))
    write(result / "evidence.json", report)
    (result / "timing-table.md").write_text("\n".join(table) + "\n", "utf8")


if __name__ == "__main__":
    summary()
