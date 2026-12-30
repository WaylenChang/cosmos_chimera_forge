"""Fit Roen's moving shoulder webbing on the pinned 81c3pack study."""
from free_motion1229 import replace_once


def revise(source: str) -> str:
    if 'function freeMotion1229(view)' not in source:
        raise ValueError('Install the free-motion gate first')
    anchor = '   reach=armReach();'
    source = replace_once(source, anchor, anchor + """
   const roenFree = role==='roen' && freeMotion1229(view);
   const walkInset = roenFree && view.clip.name==='chr_walk' ? .010 : 0;
   const runInset = roenFree && view.clip.name==='chr_run' ? .024 : 0;""")
    anchor = '      const sleeve=reach*S(10,13,j)*(1-S(14,17,j));'
    source = replace_once(source, anchor, anchor + """
      // Stay on the torso instead of picking up the passing sleeve as
      // support. Taper both returns before solving the surface constraints.
      const turnInset = walkInset*S(21,24,j)*(1-S(25,28,j));
      const chestInset = runInset*S(9,14,j)*(1-S(19,23,j));""")
    source = replace_once(source,
        'a.v.x-=Math.sign(a.v.x)*.009*sleeve;',
        'a.v.x-=Math.sign(a.v.x)*(.009*sleeve+turnInset+chestInset);')
    anchor = '      q.x-=Math.sign(q.x)*reach*.062*S(.015,.08,q.z);'
    return replace_once(source, anchor, anchor + """
      // The harness pad is sewn across the upper return.
      q.x-=Math.sign(q.x)*runInset;""")
