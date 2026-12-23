"""Studio comparison using exact rendered model/stock pose angles and independent icons."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from argparse import ArgumentParser
def font(n,bold=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if bold else '')+'.ttf',n)
def label(d,p,s,n=16,bold=False,color='#eee3cc'):d.text(p,s,font=font(n,bold),fill=color)
def full(im,p,xy,box):
 a=Image.open(p).convert('RGBA');a.thumbnail(box,Image.Resampling.LANCZOS);im.paste(a,xy,a)
def board(out,old):
 views=(('front','Side profile'),('quarter','Three-quarter'),('gui','Stock GUI pose'),('third-right-broad','Third-person pose*'),('first-right-broad','First-person pose*'))
 image=Image.new('RGB',(1500,1000),'#1c242d');d=ImageDraw.Draw(image)
 label(d,(24,14),'NIGHTWATCH LONGBOW · F013 ARCHIVAL HOLD',30,True)
 label(d,(25,54),'Prior v2 vs new hand-authored v3 · exact model geometry / actual stock pose matrices · offline studio views',16)
 label(d,(25,77),'* Isolated stock transforms, broad-side studio camera; no equipped player/client screenshot. The prior GUI frame clips the right edge.',15,color='#b9c5cc')
 for i,(view,title)in enumerate(views):
  x=20+i*292;label(d,(x+7,108),title,18,True)
  for j,variant in enumerate(('prior-renders','new-renders')):
   y=138+j*306
   d.rounded_rectangle((x,y,x+280,y+284),radius=5,fill='#303943')
   label(d,(x+8,y+8),'PRIOR' if j==0 else 'V3 CANDIDATE',13,True)
   full(image,out/variant/(view+'.png'),(x+9,y+18),(270,270))
 label(d,(25,769),'Riser & wrap detail (cropped intentionally)',21,True)
 for j,variant in enumerate(('prior-renders','new-renders')):
  x=36+j*340
  d.rounded_rectangle((x,804,x+325,987),radius=5,fill='#303943')
  full(image,out/variant/'grip-detail.png',(x+84,807),(175,175))
  label(d,(x+12,817),'Prior'if j==0 else 'New',15,True)
 label(d,(760,790),'V3 physical form',20,True)
 for i,row in enumerate(('Longer braced arc (32.53 vs 24.21 units)','Tapered reflex limbs, feather laminations','Recurved brass nocks, centered sinew string','Quiet leather grip, small owl-eye clasp','Exact centered GUI and grip anchors','Still OFF: no title, selector or gameplay authority')):
  label(d,(760,824+i*25),row,17,color='#d7e2e3')
 image.save(out/'Model-Comparison.png')
 icons=Image.new('RGB',(1080,360),'#1c242d');d=ImageDraw.Draw(icons)
 label(d,(22,12),'INVENTORY · independent native pixel artwork',28,True)
 label(d,(23,46),'Actual 1x light/dark slots, pixel-scale close-up, no smoothing or cropped edges.',16)
 for i,(source,name) in enumerate(((old/'nightwatch-16.png','Prior native16'),(old/'nightwatch-32.png','Prior native32'),(out/'inventory-16.png','V3 native16'),(out/'inventory-32.png','V3 native32'))):
  x=25+i*265;label(d,(x,78),name,19,True)
  a=Image.open(source).convert('RGBA')
  for j,c in enumerate(('#a4a4a4','#353944')):
   px=x+43*j;d.rectangle((px,108,px+35,143),fill=c);icons.paste(a,(px+2,110),a)
  size=192;b=a.resize((size,size),Image.Resampling.NEAREST)
  d.rectangle((x,155,x+size-1,155+size-1),fill='#303943');icons.paste(b,(x,155),b)
 icons.save(out/'Inventory-Comparison.png')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);p.add_argument('old',type=Path);a=p.parse_args();board(a.out,a.old)
