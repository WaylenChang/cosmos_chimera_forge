"""Replay the captured arm mesh with the same triangle intersection test."""

from cloth166 import room, digest
from replay161 import replay
import json
import sys

capture = room / "surface"
if (
    digest(capture / "studio.js")
    != json.loads((capture / "served.json").read_bytes())["studio.js"]
):
    raise ValueError("Capture drift")
check = "--check" in sys.argv
replay(capture if check else room, check, capture / "result.json", "surface166.cjs")
