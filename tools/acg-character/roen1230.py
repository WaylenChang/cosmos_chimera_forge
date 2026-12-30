"""Adjust Roen's moving webbing on the verified Duo 1229 room."""
from free_motion1229 import replace_once


def revise(s: str) -> str:
    def edit(old,new):
        nonlocal s
        s=replace_once(s,old,new)
    edit("const chestInset = runInset*S(9,14,j)*(1-S(19,23,j));",
         """// Clear the headset on the shoulder. Bend toward the chest
      // before the sleeve can become the false support for the strap.
      const chestInset = runInset*(S(13,16,j)*(1-S(19,23,j))
       -.645*S(3,6,j)*(1-S(11,15,j)));""")
    edit("q.x-=Math.sign(q.x)*runInset;", "q.x-=Math.sign(q.x)*runInset*.23;")
    edit("a.v.x-=Math.sign(a.v.x)*(.009*sleeve+turnInset+chestInset);",
         """const medial = runInset ? .004*S(13,15,j)*(1-S(16,18,j))*(1-S(.096,.13,Math.abs(a.v.x))) : 0;
       a.v.x-=Math.sign(a.v.x)*(.009*sleeve+turnInset+chestInset-medial);
       if(runInset){
        // Keep the loose return near its rest tangent before the final
        // radial contact solve. Leave the terminal hardware on its mount.
        const wrap=S(21,25,j)*(1-S(29,34,j));
        a.v.z+=.285*wrap*(p.getZ(a.i)-a.v.z);
       }""")
    marker="       const need=height+(leather?.007:pad?.0036:.0019)"
    edit(marker,marker+"""
        +(runInset ? .0032*S(7,8,j)*(1-S(9,10,j))-.002*S(11,14,j)*(1-S(17,19,j)) : 0)""")
    return s
