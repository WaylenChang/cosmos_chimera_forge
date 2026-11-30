from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
d=Path(__file__).resolve().parent/'anatomy-check';font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',17)
def compare(name,ids,names,w,h):
    o=Image.new('RGB',(len(ids)*(w+5)+5,2*(h+29)+5),'#26333b');draw=ImageDraw.Draw(o)
    for j,prefix in enumerate(('Kairos-refined','Kairos-anatomy')):
        for i,(k,label) in enumerate(zip(ids,names)):
            im=Image.open(d/f'{prefix}-{k}.png');im.thumbnail((w,h));x=5+i*(w+5);y=5+j*(h+29);o.paste(im,(x,y));draw.text((x+4,y+h),('修前　','修後　')[j]+label,font=font,fill='white')
    o.save(d.parent.parent/f'Kairos-{name}.jpg',quality=94)
compare('face-anatomy',['face0','face1','face2','earR'],['正面','斜側','側面','右耳'],268,270)
compare('stance-anatomy',['standing','feet0','feet2','thumb0'],['全身站姿','雙足正面','鞋底側面','握竿虎口'],238,278)
compare('expression-anatomy',['speechA','speechO','earL','thumb1'],['A 口型','閉眼 O 口型','左耳','拇指根部'],244,245)
