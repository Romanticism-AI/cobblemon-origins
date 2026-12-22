"""Exact front orthographic geometry diagram; no native client footage."""
from pathlib import Path
from math import sin,cos,radians
from PIL import Image,ImageDraw,ImageFont
import json,sys
root,out=map(Path,sys.argv[1:]);d=json.loads((root/'Review-Only.json').read_text())
W,H=1230,9*196+100;board=Image.new('RGB',(W,H),'#202c34');draw=ImageDraw.Draw(board);font=lambda n,b=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
draw.text((20,12),'ORIGINS / Hunter weapon pose studies',font=font(28,True),fill='#f4e8d7');draw.text((20,51),'Exact Java cuboid front orthographic diagrams • neutral carrier cannot animate • OFF / no arrows or gameplay',font=font(15),fill='#d4e0df')
for row,(id_,entry) in enumerate(sorted(d['models'].items(),key=lambda e:e[0])):
 y=94+196*row;draw.text((20,y+72),entry['label'],font=font(15,True),fill='#f5e3c3')
 for col,state in enumerate(('rest','half','full')):
  slug=id_.split('/')[1]+'_'+state;path=root/slug;model=json.loads((path/(slug+'.json')).read_text());tex=Image.open(path/(slug+'.png')).convert('RGB');x=270+col*310
  draw.rectangle((x,y,x+298,y+181),fill='#33444d',outline='#60747a');draw.text((x+6,y+3),state.upper(),font=font(12,True),fill='#dce7de')
  for p in sorted(model['elements'],key=lambda p:-p['from'][2]):
   a,b=p['from'],p['to'];cx,cy,_=p['rotation']['origin'];ang=radians(p['rotation']['angle']);c,s=cos(ang),sin(ang)
   points=[(x+63+9.3*(cx+c*(u-cx)-s*(v-cy)),y+172-9.3*(cy+s*(u-cx)+c*(v-cy))) for u,v in ((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1]))]
   uv=p['faces']['north']['uv'];color=tex.getpixel((round((uv[0]+uv[2])*4),round((uv[1]+uv[3])*4)))
   draw.polygon(points,fill=color)
board.save(out)
