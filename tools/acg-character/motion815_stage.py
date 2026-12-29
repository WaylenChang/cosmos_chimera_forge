"""Amemori 815 study. Build once from live-verified 814D and leave every prior study intact."""

import os

os.environ["ROOM814"] = "814d"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import motion814_stage as src
from motion814_stage import (
    control,
    m,
    read,
    write,
    digest,
    once,
    ENTRY,
    patch,
    socket,
    sys,
    subprocess,
    tempfile,
    Path,
)

TAG = os.getenv("ROOM815", "815")
PORT = {
    "815p": 19666,
    "815": 19667,
    "815b": 19668,
    "815c": 19669,
    "815d": 19670,
    "815e": 19671,
    "815f": 19672,
}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = src.STAGE.with_name("motion" + TAG)
HOME = src.HOME.with_name("motion815")
OUT = HOME / TAG
META = STAGE / "815.json"


def build():
    from motion815_perf import optimize

    pins = read(src.META)
    assert pins["inputs"]["studio.js"].startswith("98b97dc08aad")
    assert pins["inputs"][m.MODEL].startswith("4651bef781da")
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for k, h in (pins["inputs"] | pins["generated"]).items():
            origin = src.STAGE / k
            assert digest(origin) == h, k
            (dest / k).hardlink_to(origin)
        m.room.verify(dest, False, pins, src.URL, ENTRY)
        write(OUT / "baseline.json", pins)
        js = (dest / "studio.js").read_text("utf8")
        ui = (dest / "room.js").read_text("utf8")
        if TAG != "815p":
            from motion815_pack import assemble

            js, ui = assemble(js, ui, dest / ("new-" + m.MODEL))
            (dest / ("new-" + m.MODEL)).replace(dest / m.MODEL)
            pins["inputs"][m.MODEL] = digest(dest / m.MODEL)
        js = optimize(js, TAG)
        js = js.replace("814D · 雨森 持武與重心", TAG.upper() + " · 雨森 持武連招")
        runner = once((dest / "verify.cjs").read_text("utf8"), src.URL + "/", URL + "/")
        for key, value in [("studio.js", js), ("room.js", ui), ("verify.cjs", runner)]:
            fresh = dest / ("new-" + key)
            fresh.write_bytes(value.encode())
            subprocess.run(["node", "--check", fresh], check=True)
            fresh.replace(dest / key)
            pins["generated" if key == "room.js" else "inputs"][key] = digest(
                dest / key
            )
        write(dest / META.name, pins)
        write(dest / "stage.json", dict(port=PORT))
        m.room.verify(dest, False, pins, URL, ENTRY)
        dest.rename(STAGE)
    print(URL, pins["inputs"]["studio.js"], pins["inputs"][m.MODEL])


def verify():
    with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
        control.base.verify()
    assert read(OUT / "baseline.json") == read(src.META)
    m.room.verify(src.STAGE, False, read(src.META), src.URL, ENTRY)
    print("Verified", TAG, URL)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
            m.room.verify(STAGE, False, read(META), URL, ENTRY)
            control.base.serve()
    elif "--verify" in sys.argv:
        verify()
    else:
        build()
