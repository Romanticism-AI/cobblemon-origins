"""Stock-free actual native32/native16 and integer-scaled comparison."""
from pathlib import Path
from PIL import Image,ImageDraw
from argparse import ArgumentParser
def board(r,out):
 im=Image.new('RGB',(1080,930),'#30343a');d=ImageDraw.Draw(im)
 for i,p in enumerate(sorted(r.glob('*new32.png'))):
  y=5+150*i;d.text((5,y),p.stem.replace('_new32','').replace('_',' ').title(),fill='white')
  for col,k in enumerate(['prior16','new32']):
   a=Image.open(r/(p.stem.replace('new32',k)+'.png')).convert('RGBA');d.text((175+440*col,y),k,fill='white')
   for n,bg in enumerate(['#32343b','#b8b0a2']):
    x=175+440*col+220*n;d.rectangle((x,y+20,x+214,y+143),fill=bg)
    for sz,dx in [(96,5),(32,113),(16,160)]:
     q=a.resize((sz,sz),Image.Resampling.NEAREST);im.paste(q,(x+dx,y+28),q)
 im.save(out)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('renders',type=Path);p.add_argument('board',type=Path);a=p.parse_args();board(a.renders,a.board)
