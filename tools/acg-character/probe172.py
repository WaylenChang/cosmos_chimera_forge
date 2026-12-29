"""Capture the first newly affected lift with its entire lead-in."""
import os
import subprocess
from cloth171 import room

def capture(folder):
    probe = (folder / "surface.js").read_text().replace(
        '["chr_run","chr_atk_sling_whirl","chr_interact_pickup"]', '["chr_interact_pickup"]'
    ).replace("chr_interact_pickup:[19]", "chr_interact_pickup:[6]").replace(
        "for(const t of times){", "for(const t of times.slice(0,7)){"
    )
    if "chr_interact_pickup:[6]" not in probe:
        raise ValueError("Probe drift")
    (folder / "lift.js").write_text(probe)
    (folder / "lift.cjs").write_text((folder / "surface.cjs").read_text().replace("'surface.js'", "'lift.js'"))
    subprocess.run(["node","lift.cjs","detail"], cwd=folder,check=True,
                   env={**os.environ,"FAST":"1","OUT":"lift"})

if __name__ == "__main__":
    capture(room)
