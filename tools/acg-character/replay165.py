"""Validate contact reconstruction on the recorded live states."""

from cloth165 import room, digest
from replay161 import replay
import json
import sys

capture = room / "material"
if (
    digest(capture / "studio.js")
    != json.loads((capture / "served.json").read_bytes())["studio.js"]
):
    raise ValueError("Capture drift")
check = "--check" in sys.argv
replay(capture if check else room, check, capture / "result.json")
