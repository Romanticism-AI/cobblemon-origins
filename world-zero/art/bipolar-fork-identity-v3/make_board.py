"""Exact prior and candidate model studio comparison, not a client screenshot."""
from pathlib import Path
from argparse import ArgumentParser
from PIL import Image,ImageDraw,ImageFont
def txt(d,xy,s,n=16,b=False,c='#eee3cc'):d.text(xy,s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',n),fill=c)
def put(im,path,xy,size):
 a=Image.open(path).convert('RGBA');a.thumbnail((size,size),Image.Resampling.LANCZOS);im.paste(a,xy,a)
def board(out,prior):
 im=Image.new('RGB',(1170,767),'#1e2730');d=ImageDraw.Draw(im)
 txt(d,(20,12),'BIPOLAR FORK · F047 / MAGNEMITE',30,True)
 txt(d,(21,54),'Curved twin-pole focus, real open aperture, brushed metal, copper winding and insulated grip.',17)
 txt(d,(21,79),'Exact Java model and native stock ItemTransform poses, offline studio review. Selected current sources unchanged.',14,c='#b5c2cc')
 for i,(label,key) in enumerate((('Inventory GUI','gui'),('Front geometry','front'),('Third person*','third-right-broad'),('First person*','first-right-broad'))):
  x=14+i*290;txt(d,(x+10,109),label,18,True)
  for j,folder in enumerate((prior,out/'renders')):
   y=138+j*264;d.rounded_rectangle((x,y,x+279,y+251),radius=5,fill='#303943');txt(d,(x+11,y+8),'PRIOR'if j==0 else'V3 CANDIDATE',13,True);put(im,folder/(key+'.png'),(x+15,y+20),231)
 txt(d,(22,674),'43 connected cuboids · 258 exact UV faces · 630 open aperture samples · centered stock GUI',17,True)
 txt(d,(22,706),'* Broad-side studio camera after native stock transform, not an equipped player/client screenshot.',15,c='#b5c2cc')
 txt(d,(22,731),'Optional candidate only; no new model data selector, carrier or gameplay mechanics assigned.',15,c='#b5c2cc')
 im.save(out/'Model-Comparison.png')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);p.add_argument('prior',type=Path);a=p.parse_args();board(a.out,a.prior)
