from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
p=Path(__file__).resolve().parent/'surface-check';d=p.parent.parent
ft=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',19)
def sheet(rows,name,w,h):
    canvas=Image.new('RGB',(len(rows[0])*(w+8)+8,len(rows)*(h+39)+8),'#1e2933');draw=ImageDraw.Draw(canvas)
    for j,row in enumerate(rows):
        for i,(file,title) in enumerate(row):
            im=Image.open(p/(file+'.png')).convert('RGB');im.thumbnail((w,h))
            x=8+i*(w+8);y=8+j*(h+39);canvas.paste(im,(x+(w-im.width)//2,y));draw.text((x+4,y+h+3),title,fill='#eee5d5',font=ft)
    canvas.save(d/name,quality=93)
sheet([[('old-grip0','原版握法'),('old-face0','原版正面'),('old-face1','原版斜側')],[('new-grip0','修訂握法'),('new-face0','修訂正面'),('new-face1','修訂斜側')]],'Kairos-surface-comparison.jpg',310,310)
sheet([[(f'new-body{i:02d}',str(i*45)+'°') for i in range(j,j+4)] for j in (0,4)]+[[('new-chr_crouch','蹲伏'),('new-chr_run','跑步'),('new-chr_fish_cast','拋竿'),('new-body13','斜俯視')]],'Kairos-tailoring.jpg',210,265)
sheet([[('new-face0','原主光'),('new-reversed-key','反向主光'),('Viseme_O','閉眼與 O 口型')]],'Kairos-face-light.jpg',310,310)
sheet([[(f'{key}-{i}',label+'  '+str(angle)+'°') for i,angle in enumerate((22,91,154))] for key,label in [('coat','外套'),('leg','工作褲'),('boot','甲板靴')]],'Kairos-tailoring-details.jpg',280,280)
