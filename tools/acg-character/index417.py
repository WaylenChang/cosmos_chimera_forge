"""Create a per-action index with explicit provenance for each measured row."""

from compare417 import ARCHIVE, ROOM, ENTRY, load, check, csv, sys, Counter


def index(last):
    check(last, partial=True)
    runs = [
        ARCHIVE / "match1798209545455350000",
        ARCHIVE / "match1798209901737574000",
        last,
    ]
    rows = {}
    for folder in runs:
        with (folder / "actions.csv").open(encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            header = next(reader)
            current = list(reader)
        clips = load(folder, "trace")["clips"]
        assert [r[0] for r in current] == list(clips)
        for i, r in enumerate(current):
            r[-1] = ENTRY + (
                "&pose=sleeve" if r[0] == "chr_sleeve_cycle" else "&gait=" + r[0][4:]
            )
            rows[r[0]] = r + [
                folder.name,
                load(folder, "served")["studio.js"],
                f"sheet{i // 30}.jpg",
                str(1 + i % 30),
            ]
    assert len(rows) == 159
    assert sum(int(r[3]) for r in rows.values()) == 5723
    print(Counter(r[7] for r in rows.values()), Counter(r[-4] for r in rows.values()))
    print("Grip max mm", max(float(r[9] or 0) for r in rows.values()))
    with (ROOM / "review417b.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header + ["量測目錄", "量測播放器 SHA-256", "圖表", "格次"])
        w.writerows(rows.values())
    for name, c in load(runs[1], "trace")["clips"].items():
        if name in ("chr_field_deploy", "chr_trap_place"):
            placed = [r for r in c["placement"] if r[1]]
            assert placed[0][0] == c["ev"] and abs(placed[-1][2]) < 1e-6
            assert all(abs(r[3] - placed[0][3]) < 1e-6 for r in placed)
    for name, c in load(last, "trace")["clips"].items():
        if c["gear"]:
            assert c["error"] < 0.0005, name


if __name__ == "__main__":
    index(ROOM / sys.argv[1])
