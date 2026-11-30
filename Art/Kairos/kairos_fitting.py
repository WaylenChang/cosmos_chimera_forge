"""Fit the project's existing humanoid surface to Kairos and set up wardrobe views."""
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
s=bpy.context.scene;d=Path(bpy.data.filepath).parent;r=bpy.data.objects['Kairos | pose rig'];unit=1.78/679
def collection(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
body=collection('Fitting | body surface')
kit=collection('Equipment | creel, fishing gear and harness')
boots=collection('Wardrobe 04 | deck boots')
exposed=collection('Wardrobe | exposed forearms')
def move(o,c):
    for old in list(o.users_collection):old.objects.unlink(o)
    c.objects.link(o)
for o in list(s.objects):
    if o.name.startswith(('Reel','Float','Creel','Rod |','Harness')):move(o,kit)
    if o.name.startswith(('Deck boot','Gum welt','Deck outsole','Deck |')):move(o,boots)
    if o.name.startswith(('Forearm and hand','Nail ')):move(o,exposed)
# View-layer excludes are independent; switching outfits never removes geometry.
layers=s.view_layers;full=layers[0];full.name='01 | Fishing outfit'
def set_exclude(layer,coll):
    layer.layer_collection.children[coll.name].exclude=True
set_exclude(full,body)
undressed=layers.new('02 | Shirt and overalls');undressed.use=False
for col in (body,bpy.data.collections['Wardrobe 01 | sea jacket']):set_exclude(undressed,col)
anatomy=layers.new('03 | Body fitting');anatomy.use=False
for col in (kit,boots,exposed,*[bpy.data.collections[n] for n in ['Wardrobe 01 | sea jacket','Wardrobe 02 | work overalls','Wardrobe 03 | linen shirt']]):set_exclude(anatomy,col)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'Kairos-v7.blend'))

