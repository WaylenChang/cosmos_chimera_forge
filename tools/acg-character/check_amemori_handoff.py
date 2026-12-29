"""Run the owning room verifiers without rebuilding, serving or switching releases."""

import argparse
from importlib import import_module
import sys

ROOMS = {
    "release": "amemori_release",
    "rollback": "amemori324",
    "414": "stage414",
    "416": "stage416",
    "426": "stage426",
    "427": "stage427",
    "428": "stage428",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rooms", nargs="*", metavar="ROOM",
                        help="One or more of " + ", ".join(ROOMS) + " (default all)")
    parser.add_argument("--live", action="store_true", help="Also verify loopback HTTP responses")
    args = parser.parse_args()
    unknown = set(args.rooms) - ROOMS.keys()
    if unknown:
        parser.error("unknown room: " + ", ".join(sorted(unknown)))
    if not __debug__:
        parser.error("verification needs Python assertions enabled")
    failed = []
    for name in dict.fromkeys(args.rooms or ROOMS):
        try:
            room = import_module(ROOMS[name])
            if name in ("release", "rollback"):
                room.verify(live=args.live)
                print(name, room.VERSION, room.URL, (room.MANIFEST["inputs"] | room.MANIFEST["generated"])["studio.js"])
            else:
                room.check(live=args.live)
        except Exception as exc:
            failed.append(name)
            print(f"{name}: {type(exc).__name__}: {exc}", file=sys.stderr)
    print("HTTP and files" if args.live else "Files only", "failed rooms:", failed or "none")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
