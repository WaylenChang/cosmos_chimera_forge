"""Keep 806's garment workers, solver inputs and synchronous recovery path."""

from motion806_stage import DEST, META, ENTRY, URL, room, read, digest, require
import json
import sys


def optimize(code):
    # A single-weapon queue does not need a rack. It still has all three
    # garment lanes. Mounting and manual probes use the original barrier.
    old = "if(scheduled799&&view.rack806?.kits.size)mail806.set(flag,id);"
    require(code.count(old) == 1, "806 lane")
    code = code.replace(
        old,
        "if(scheduled799&&id>1&&dt>0&&view.defer96&&window.armed803?.menu[view.clip?.name])mail806.set(flag,id);",
    )
    return code


def pilot():
    """Run the scheduler alone on the identical 806 rig for a bounded A/B."""
    import socket

    pins = read(META)
    room.verify(DEST, True, pins, URL, ENTRY)
    pilot = DEST.parent / "motion807pilot"
    with socket.socket() as sock:
        require(sock.connect_ex(("127.0.0.1", 19620)) != 0, "pilot occupied")
    pilot.mkdir(exist_ok=True)
    for key, expected in pins["inputs"].items():
        f = pilot / key
        if key == "studio.js":
            f.write_bytes(optimize((DEST / key).read_text("utf8")).encode())
            pins["inputs"][key] = digest(f)
        elif key == "verify.cjs":
            temp = f.with_suffix(".pilot")
            temp.write_bytes(
                (DEST / key)
                .read_bytes()
                .replace(b"127.0.0.1:19618", b"127.0.0.1:19620")
            )
            temp.replace(f)
            pins["inputs"][key] = digest(f)
        elif not f.exists():
            f.hardlink_to(DEST / key)
        require(digest(f) == pins["inputs"][key], key)
    (pilot / "stage.json").write_text(json.dumps({"port": 19620}))
    (pilot / "pilot.json").write_text(json.dumps(pins, indent=2))
    room.serve(pilot, pins, ENTRY)


if __name__ == "__main__" and "--pilot" in sys.argv:
    pilot()
