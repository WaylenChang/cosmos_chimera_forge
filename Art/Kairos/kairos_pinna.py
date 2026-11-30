"""Reveal the outer ear and sculpt the branching ridges into the pinna surface."""
from pathlib import Path
import bpy,math
u=1.78/679
segments=[((1.8,62.1),(3.0,59.9)),((3,59.9),(3.65,57.4)),((3.65,57.4),(2.95,55.6)),((2.95,55.6),(.8,53.7)),((.8,53.7),(-.9,53.3))]
fork=[((2.95,55.6),(3.35,53.4)),((3.35,53.4),(2.55,51.45))]
def dist(y,h,line):
    (a,b),(c,d)=line;t=max(0,min(1,((y-a)*(c-a)+(h-b)*(d-b))/((c-a)**2+(d-b)**2)))
    return math.hypot(y-a-t*(c-a),h-b-t*(d-b))
for side,sg in [('L',1),('R',-1)]:
    o=bpy.data.objects['Ear.'+side]
    for v in o.data.vertices:
        x,y,z=v.co/u;h=684-z
        if abs(x)<25.5:continue
        a=min(dist(y,h,ln) for ln in segments);b=min(dist(y,h,ln) for ln in fork)
        ridge=max(1.9*math.exp(-(a/.90)**2),1.10*math.exp(-(b/.79)**2))
        relief=ridge-2.1*math.exp(-((y+.62)/1.72)**2-((h-58.4)/1.96)**2)+1.65*math.exp(-((y+2.7)/1.08)**2-((h-58.1)/1.72)**2)
        v.co.x+=sg*u*relief
    o.data.update()
for o in bpy.context.scene.objects:
    if not o.name.startswith('Temple | tapered sideburn'):continue
    for v in o.data.vertices:
        x,y,z=v.co/u;h=684-z;t=max(0,min(1,(h-41)/16));t=t*t*(3-2*t)
        v.co.y-=u*3.2*t*math.exp(-((y+2.0)/7.5)**2)
    o.data.update()
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
