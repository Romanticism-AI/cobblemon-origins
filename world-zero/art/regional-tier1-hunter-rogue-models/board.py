from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import sys
p=Path(sys.argv[1]);out=Path(sys.argv[2]);b=Image.new('RGB',(1000,1480),'#28343b');d=ImageDraw.Draw(b)
font=lambda n,bd=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bd else 'DejaVuSans.ttf',n)
d.text((20,12),'ORIGINS / Tier I Hunter and Rogue geometry',font=font(24,True),fill='#f6ead3')
d.text((20,49),'Exact Java cuboid studio render, editable Blockbench source | NOT client footage',font=font(13),fill='#d2dedb')
for row,(slug,label) in enumerate([('frostpine_winter_bow','Frostpine Winter Bow'),('ashford_ashwood_bow','Ashford Ashwood Bow'),('frostpine_needle_knife','Frostpine Needle Knife'),('reedlock_bramble_knives','Reedlock Bramble Knives'),('ashford_flint_knives','Ashford Flint Knives')]):
 y=80+row*278;d.text((20,y),label,font=font(18,True),fill='#f9ebd7')
 for col,v in enumerate(('front','oblique-right','rear')):
  im=Image.open(p/('ORIGINS-tier1-hunter-rogue-render-'+slug)/(v+'.png')).convert('RGBA');im.thumbnail((240,240))
  x=20+col*325;d.rectangle((x,y+26,x+309,y+269),fill='#3c4b54',outline='#63747b');b.paste(im,(x+35,y+26),im);d.text((x+8,y+252),v,font=font(11),fill='#dfdfd2')
b.save(out)
