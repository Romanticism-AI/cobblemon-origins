from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import sys
p=Path(sys.argv[1]);out=Path(sys.argv[2]);b=Image.new('RGB',(1110,1030),'#28343b');d=ImageDraw.Draw(b)
font=lambda n,bd=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bd else 'DejaVuSans.ttf',n)
d.text((20,12),'ORIGINS / Tier III Rogue blade geometry',font=font(24,True),fill='#f6ead3')
d.text((20,49),'Studio render of exact Java cuboids, original pixel swatches and Blockbench source | NOT client footage',font=font(13),fill='#d2dedb')
for row,(slug,label) in enumerate([('iceglass_ranger_blades','Iceglass Ranger Blades'),('thunderhead_ranger_blades','Thunderhead Ranger Blades'),('ashen_ranger_blades','Ashen Ranger Blades')]):
 y=84+row*310;d.text((20,y),label,font=font(18,True),fill='#f9ebd7')
 for col,v in enumerate(('front','oblique-right','rear')):
  im=Image.open(p/('ORIGINS-tier3-rogue-render-'+slug)/(v+'.png')).convert('RGBA');im.thumbnail((270,270))
  x=20+col*360;d.rectangle((x,y+28,x+337,y+296),fill='#3c4b54',outline='#63747b');b.paste(im,(x+34,y+28),im);d.text((x+8,y+279),v,font=font(11),fill='#dfdfd2')
b.save(out)
