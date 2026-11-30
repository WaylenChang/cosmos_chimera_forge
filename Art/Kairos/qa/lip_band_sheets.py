from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parent/'lip-band';ft=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',15)
def sheet(name,rows,w,h):
    o=Image.new('RGB',(len(rows[0])*(w+4)+4,len(rows)*(h+27)+4),'#25323a');dr=ImageDraw.Draw(o)
    for j,row in enumerate(rows):
        for i,(tag,label,caption) in enumerate(row):
            im=Image.open(d/f'Kairos-{tag}-{label}.png');im.thumbnail((w,h));x=4+i*(w+4);y=4+j*(h+27);o.paste(im,(x,y));dr.text((x+4,y+h+2),caption,font=ft,fill='white')
    o.save(d.parent.parent/f'Kairos-{name}.jpg',quality=94)
tags=[('anatomy','修前'),('dialogue-fit','修後')]
sheet('lips-review',[[(tag,k,t+'　'+l) for k,l in [('Basis0','閉口'),('A0','A'),('O0','O'),('O42','O 斜側')]] for tag,t in tags],246,167)
sheet('headband-review',[[(tag,'band'+str(i),t+'　'+str(i*45)+'°') for i in (0,2,4,6)] for tag,t in tags],236,194)
sheet('lips-all',[ [('dialogue-fit',k+'0',k) for k in row] for row in [('Basis','MBP','A','O'),('E','I','U','AI')]],230,156)
