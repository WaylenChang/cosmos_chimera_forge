"""Restore the exact 802 worker creation in the stopped private 803 trial only."""

import shutil
import socket
from motion803_stage import (
    STAGE,
    OUT,
    PORT,
    REV,
    META,
    Before,
    m,
    read,
    write,
    once,
    ENTRY,
    URL,
)


def repair():
    assert REV == 803 and STAGE.name == "motion803"
    with socket.socket() as s:
        assert s.connect_ex(("127.0.0.1", PORT)) != 0
    pins = read(META)
    m.room.verify(STAGE, False, pins, URL, ENTRY)
    backup = OUT / "failed-worker-start"
    backup.mkdir(exist_ok=False)
    dst = STAGE / "studio.js"
    old = (Before.STAGE / "studio.js").read_text("utf8")
    assert (
        m.digest(Before.STAGE / "studio.js")
        == read(OUT / "plan.json")["baseline"]["studio.js"]
    )
    js = dst.read_text("utf8")

    def boot(src):
        return next(
            line
            for line in src.splitlines()
            if "workerSource415[key]??workerSource415.silk" in line
        )

    assert "importScripts" in boot(js) and "importScripts" not in boot(old)
    fixed = once(js, boot(js), boot(old))
    for f in [dst, META]:
        shutil.copyfile(f, backup / f.name)
        assert m.digest(backup / f.name) == m.digest(f)
    dst.write_bytes(fixed.encode("utf8"))
    pins["inputs"]["studio.js"] = m.digest(dst)
    write(META, pins)
    m.room.verify(STAGE, False, pins, URL, ENTRY)
    print("Restored", pins["inputs"]["studio.js"])


if __name__ == "__main__":
    repair()
