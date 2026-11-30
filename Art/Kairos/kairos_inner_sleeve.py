import bpy,math
s=bpy.context.scene;unit=1.78/679
for side in 'LR':
    ob=bpy.data.objects['Linen | tucked sleeve.'+side]
    for vert in ob.data.vertices:
        x=abs(vert.co.x)/unit;f=math.exp(-((x-83)/26)**4)
        pivot=(684-132)*unit
        vert.co.z=pivot+(vert.co.z-pivot)*(1-.28*f)-.003*f
        vert.co.y=.007+(vert.co.y-.007)*(1-.27*f)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
