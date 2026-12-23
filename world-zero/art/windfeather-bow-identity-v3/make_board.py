"""Actual exact model geometry + official stock matrices studio comparison."""
from argparse import ArgumentParser
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',n)
def text(d,p,s,n=16,b=False,c='#eadfca'):d.text(p,s,font=font(n,b),fill=c)
def put(im,path,xy,box):
 a=Image.open(path).convert('RGBA');a.thumbnail(box,Image.Resampling.LANCZOS);im.paste(a,xy,a)
def board(out,selected):
 views=(('front','Side profile'),('quarter','Three-quarter'),('gui','Stock GUI'),('third-right-broad','Third-person pose*'),('first-right-broad','First-person pose*'))
 im=Image.new('RGB',(1470,1050),'#1d252e');d=ImageDraw.Draw(im)
 text(d,(23,14),'WINDFEATHER BOW · F004 / PIDGEY',30,True)
 text(d,(24,54),'Prior held study vs V3 braced and fully drawn shapes · warm walnut / cream feather vanes / teal horn / brass',17)
 text(d,(24,80),'* Actual stock display matrices, isolated broad-side studio cameras; not a native equipped-player screenshot or active bow mechanic.',15,c='#b9c6cd')
 for i,(view,label)in enumerate(views):
  x=16+i*290;text(d,(x+8,110),label,18,True)
  for j,variant in enumerate(('prior-renders','idle-renders','draw-renders')):
   y=139+j*265;d.rounded_rectangle((x,y,x+280,y+253),radius=5,fill='#303943')
   text(d,(x+9,y+7),('PRIOR HELD STUDY','V3 BRACED','V3 DRAW GEOMETRY')[j],13,True)
   put(im,out/variant/(view+'.png'),(x+22,y+20),(238,238))
 text(d,(24,943),'Both new limbs flex under drawn geometry',22,True)
 text(d,(24,974),'24.26 → 23.11 raw units in height; nocks move inward/down, linen string segments meet one exact nocking point.',17,c='#cbd8da')
 text(d,(24,1002),'Current flat inventory icon and carrier are unchanged. No native selector, draw hook or reward authority is added by this art candidate.',16,c='#adbbc1')
 im.save(out/'Model-Comparison.png')
 detail=Image.new('RGB',(1100,430),'#1d252e');d=ImageDraw.Draw(detail)
 text(d,(20,12),'WINDFEATHER INVENTORY / MATERIAL DETAIL',26,True)
 text(d,(20,48),'Original selected art vs independent hand-keyed V3 previews · exact native slot scale and enlarged pixels.',15)
 for i,(path,name)in enumerate(((selected,'Selected prior32'),(out/'inventory-16.png','V3 native16'),(out/'inventory-32.png','V3 native32'))):
  x=20+i*210;text(d,(x,82),name,17,True);a=Image.open(path).convert('RGBA')
  for j,c in enumerate(('#aaa','#353944')):
   q=x+j*42;d.rectangle((q,111,q+35,147),fill=c);detail.paste(a,(q+2,113),a)
  b=a.resize((180,180),Image.Resampling.NEAREST);d.rectangle((x,155,x+179,334),fill='#303943');detail.paste(b,(x,155),b)
 text(d,(660,83),'Walnut / saddle / feather layers',17,True)
 d.rectangle((660,112,1070,400),fill='#303943');put(detail,out/'idle-renders/grip-detail.png',(723,114),(284,284))
 text(d,(21,370),'No clipping of new full model views. Detail crop intentional.',15,c='#b9c6cd')
 detail.save(out/'Inventory-and-Detail.png')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);p.add_argument('selected_icon',type=Path);a=p.parse_args();board(a.out,a.selected_icon)
