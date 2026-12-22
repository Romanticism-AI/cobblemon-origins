from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import json,sys
p=Path(sys.argv[1]);out=Path(sys.argv[2]);b=Image.new('RGB',(1340,950),'#28343b');d=ImageDraw.Draw(b)
font=lambda n,bd=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bd else 'DejaVuSans.ttf',n)
d.text((20,12),'ORIGINS / Eight Warrior club and hammer geometries',font=font(24,True),fill='#f6ead3')
d.text((20,49),'Tier I, II, III · three realms · exact Java geometry studio render | NOT native client footage',font=font(13),fill='#d2dedb')
src=json.loads((Path(__file__).resolve().parent/'geometry.json').read_text())
for i,s in enumerate(src['models']):
 x=20+i%3*440;y=89+i//3*280;slug=s['identity'].split('/')[1]
 d.text((x,y),s['label'],font=font(18,True),fill='#f9ebd7')
 for col,v in enumerate(('front','oblique-right')):
  im=Image.open(p/('ORIGINS-warrior-render-'+slug)/(v+'.png')).convert('RGBA');im.thumbnail((205,205))
  xx=x+col*212;d.rectangle((xx,y+28,xx+207,y+243),fill='#3c4b54',outline='#63747b');b.paste(im,(xx,y+32),im);d.text((xx+8,y+226),v,font=font(11),fill='#dfdfd2')
b.save(out)
