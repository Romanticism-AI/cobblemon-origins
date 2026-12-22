from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import json,sys
p=Path(sys.argv[1]);out=Path(sys.argv[2]);b=Image.new('RGB',(1520,820),'#28343b');d=ImageDraw.Draw(b)
font=lambda n,bd=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bd else 'DejaVuSans.ttf',n)
d.text((20,12),'ORIGINS / Nine Warrior shield geometries',font=font(24,True),fill='#f6ead3')
d.text((20,49),'Tier I, II, III · front, oblique and rear grasp · exact Java models studio render | native shield behavior NOT verified',font=font(13),fill='#d2dedb')
src=json.loads((Path(__file__).resolve().parent/'geometry.json').read_text())
for i,s in enumerate(src['models']):
 x=20+i%3*500;y=86+i//3*240;slug=s['identity'].split('/')[1]
 d.text((x,y),s['label'],font=font(17,True),fill='#f9ebd7')
 for col,v in enumerate(('front','oblique-right','rear')):
  im=Image.open(p/('ORIGINS-shield-render-'+slug)/(v+'.png')).convert('RGBA');im.thumbnail((160,160))
  xx=x+col*164;d.rectangle((xx,y+28,xx+160,y+208),fill='#3c4b54',outline='#63747b');b.paste(im,(xx,y+29),im);d.text((xx+8,y+190),v,font=font(11),fill='#dfdfd2')
b.save(out)
