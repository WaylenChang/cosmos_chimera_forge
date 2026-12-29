"""Finalize only the local 803 preview, retaining the first action menu and fist tracks."""

import shutil
import struct
import socket
from motion803_stage import (
    STAGE,
    META,
    OUT,
    HOME,
    PORT,
    REV,
    URL,
    ENTRY,
    m,
    read,
    write,
    group,
    dumps,
    once,
    channel_data,
    np,
)
from motion803_panel import fix


def finish():
    assert REV == 803
    fix()
    with socket.socket() as s:
        assert s.connect_ex(("127.0.0.1", PORT)) != 0
    backup = OUT / "folded-picker"
    pins = read(META)
    src = STAGE / m.MODEL
    js = (STAGE / "studio.js").read_text("utf8")
    menu = read(OUT / "menu.json")
    plan = read(OUT / "trial.json")
    rows = {r["clip"]: r for r in read(HOME / "support/trial.json")}
    for name in [OUT / "menu.json", OUT / "trial.json", src]:
        shutil.copyfile(name, backup / name.name)
        assert m.digest(name) == m.digest(backup / name.name)
    raw, d, _ = m.read(src)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    index = {c["name"]: c for c in d["animations"]}
    i, j, g = group(js, 529)
    for r in plan:
        k = r["clip"]
        if k.startswith("chr_wpn_"):
            label = "軍旗・待機" if "banner" in k else "長槍・待機"
            g["labels"][k] = menu["actions"][k]["label"] = r["label"] = label
        if k not in rows or r["source"] == rows[k]["source"]:
            continue
        assert r["family"] == "unarmed", k
        r.update(rows[k])
        q = dict(np.load(HOME / r["folder"] / r["file"]))
        c = index[k]
        extras = c["extras"]
        channel_data(q, d, binary, c, r)
        c["extras"] = extras
    js = js[:i] + dumps(g) + js[j:]
    js = once(
        js,
        "if(row.baseClip||!key.startsWith('chr_'+prefix+'_'))continue;",
        "if(row.baseClip||!(key.startsWith('chr_'+prefix+'_')||(prefix==='def'&&key.startsWith('chr_wpn_'))))continue;",
    )
    a = js.index("const combat794=") + len("const combat794=")
    import json

    _, end = json.JSONDecoder().raw_decode(js, a)
    js = js[:a] + dumps(menu["actions"]) + js[end:]
    write(OUT / "menu.json", menu)
    write(OUT / "trial.json", plan)
    src.write_bytes(m.encode(d, binary))
    (STAGE / "studio.js").write_bytes(js.encode("utf8"))
    for name in ("studio.js", m.MODEL):
        pins["inputs"][name] = m.digest(STAGE / name)
        print(name, pins["inputs"][name])
    write(META, pins)
    m.room.verify(STAGE, False, pins, URL, ENTRY)


if __name__ == "__main__":
    finish()
