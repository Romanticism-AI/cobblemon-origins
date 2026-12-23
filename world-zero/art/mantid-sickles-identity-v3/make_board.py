"""Studio presentation of actual Java cuboids, atlas and stock pose matrices."""
from argparse import ArgumentParser
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',n)
def txt(d,p,s,n=16,b=False,c='#eee3cc'):d.text(p,s,font=font(n,b),fill=c)
def put(im,f,xy,box):
 a=Image.open(f).convert('RGBA');a.thumbnail(box,Image.Resampling.LANCZOS);im.paste(a,xy,a)
def board(out,prior):
 im=Image.new('RGB',(1430,910),'#1e2730');d=ImageDraw.Draw(im)
 txt(d,(23,13),'MANTID SICKLES · F054 / SCYTHER',31,True)
 txt(d,(24,55),'Pale hooked chitin blades, deeply green carapace ribs, bronze socket guards and wrapped handles.',17)
 txt(d,(24,82),'Actual Java geometry + official stock ItemTransform matrices, offline studio review. Pair is inventory only; no dual-hand selector.',15,c='#b5c2cc')
 columns=(('Pair GUI','prior-pair-renders','pair-renders','gui'),('Single side','prior-right-renders','right-renders','front'),('Single GUI','prior-right-renders','right-renders','gui'),('Third-person pose*','prior-right-renders','right-renders','third-right-broad'),('First-person pose*','prior-right-renders','right-renders','first-right-broad'))
 for i,(label,old,new,view) in enumerate(columns):
  x=16+i*280;txt(d,(x+9,117),label,19,True)
  for j,variant in enumerate((old,new)):
   y=150+j*270
   d.rounded_rectangle((x,y,x+270,y+257),radius=5,fill='#303943')
   txt(d,(x+10,y+7),'PRIOR'if j==0 else'V3 CANDIDATE',13,True)
   put(im,out/variant/(view+'.png'),(x+15,y+20),(240,240))
 txt(d,(23,707),'Expanded material study',20,True)
 d.rounded_rectangle((25,748,390,900),radius=5,fill='#303943');put(im,out/'right-renders/grip-detail.png',(132,748),(150,150))
 txt(d,(34,764),'Chitin / collar',16,True)
 txt(d,(425,750),'51 connected cubes per mirrored weapon; 102 in the pair',18,True)
 txt(d,(425,780),'Two exact connected components in pair GUI. No first/third-person pair.',16,c='#cbd8dc')
 txt(d,(425,807),'Native stock anchors and full-frame GUI bounds checked; original selected icon unchanged.',16,c='#cbd8dc')
 txt(d,(425,834),'* Broad-side camera after exact stock transform; not a real player/client screenshot.',15,c='#b6c5cc')
 im.save(out/'Model-Comparison.png')
 icons=Image.new('RGB',(1010,370),'#1d252e');d=ImageDraw.Draw(icons)
 txt(d,(20,12),'MANTID SICKLES · INVENTORY REVIEW ONLY',27,True)
 txt(d,(21,47),'Actual prior selected icon; independent 16 and 32 pixel paired silhouettes, never auto-installed.',16)
 for i,(f,name) in enumerate(((prior,'Prior selected native'),(out/'inventory-16.png','V3 native16'),(out/'inventory-32.png','V3 native32'))):
  x=23+i*330;txt(d,(x,82),name,19,True);a=Image.open(f).convert('RGBA')
  for j,c in enumerate(('#aaa','#353944')):
   px=x+j*43;d.rectangle((px,112,px+35,147),fill=c);icons.paste(a,(px+2,114),a)
  b=a.resize((202,202),Image.Resampling.NEAREST);d.rectangle((x,156,x+201,357),fill='#303943');icons.paste(b,(x,156),b)
 icons.save(out/'Inventory-Comparison.png')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);p.add_argument('prior_icon',type=Path);a=p.parse_args();board(a.out,a.prior_icon)
