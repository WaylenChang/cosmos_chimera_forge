"""Stage the additional continuous survey instruments without changing the player."""

from pathlib import Path
from cloth160c import room, digest
import subprocess


def stage():
    if (
        digest(room / "studio.js")
        != "7ca6c5940901974f22d1e567f33c3c0dc26b3b761c68f3bed56b40750370bb4a"
    ):
        raise ValueError("160c drift")
    probe = (room / "mineHold.js").read_text()
    code = Path(__file__).with_name("strain160.js").read_text()
    code = code.replace(
        "/* ARM_TRIANGLES */",
        probe[
            probe.index(" const g=body.geometry.fittingSource") : probe.index(
                " function probe(q,rest="
            )
        ],
    )
    source = (room / "screen156.js").read_text()
    source = (
        source.replace(" const cuts=new Map();", " const bottomCuts=new Map();")
        .replace("cuts.has(m)", "bottomCuts.has(m)")
        .replace("cuts.get(m)", "bottomCuts.get(m)")
        .replace("cuts.set(m", "bottomCuts.set(m")
    )
    source = source.replace(" const a=new V()", code + "\n const a=new V()")
    source = source.replace(
        "rows.push({t,panels:",
        """const hits=rows.length%6===0||t===c.duration?contacts(panels):null;
   rows.push({t,hits,strain:panels.map(strain),panels:""",
    )
    subprocess.run(["node", "--check"], input=source.encode(), check=True)
    (room / "survey.js").write_text(source)
    runner = (room / "screen.cjs").read_text().replace("'screen156.js'", "'survey.js'")
    (room / "survey.cjs").write_text(runner)


if __name__ == "__main__":
    stage()
