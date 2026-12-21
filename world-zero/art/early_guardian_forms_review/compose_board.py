"""Stock-free art alternatives beside prior and corrected GUI. Stock reference separate private output."""
from PIL import Image,ImageDraw
from pathlib import Path
from argparse import ArgumentParser
def board(r,out,private):
 im=Image.new('RGB',(1400,1160),'#30343a');d=ImageDraw.Draw(im)
 names=[('boulder_mace','F001 Boulder Mace'),('stonefist_gauntlets','F001 Stonefist Gauntlets'),('starweaver_mace','F011 Starweaver Mace • legacy review'),('lunar_aegis','F011 Lunar Aegis • legacy review')]
 for x,t in enumerate(['Prior declared GUI','Prior exact GUI-fit','New declared GUI','New front','Old / New inventory pixels: 64 / 32 / 16']):d.text((x*240+4,4),t,fill='white')
 for y,(k,label) in enumerate(names):
  Y=27+y*278;d.text((5,Y),label,fill='white')
  for x,(suffix,view) in enumerate([('old','gui'),('fit','gui'),('final','gui'),('final','front')]):
   p=r/f'{k}_{suffix}-{view}.png'
   if p.is_file():im.paste(Image.open(p).convert('RGB').resize((224,224),Image.Resampling.LANCZOS),(240*x,Y+22))
   else:d.text((240*x+5,Y+118),'No prior 3D source',fill='#c2bcc2')
  for n,s in enumerate((k+'_old',k+'_final')):
   a=Image.open(r/s/'icon.png').convert('RGBA')
   for col,bg in enumerate(('#363741','#bab3a6')):
    x=966+210*col;yy=Y+30+n*100;d.rectangle((x,yy,x+205,yy+94),fill=bg)
    for sz,dx in ((64,5),(32,92),(16,139)):
     z=a.resize((sz,sz),Image.Resampling.NEAREST);im.paste(z,(x+dx,yy+10),z)
 im.save(out)
 # isolated held shape private scale reference, same camera/model transform; not native game.
 w=Image.new('RGB',(1350,320),'#30343a');d=ImageDraw.Draw(w)
 for x,k in enumerate(['private_stock_mace','boulder_mace_old','boulder_mace_final','stonefist_gauntlets_old','stonefist_gauntlets_final']):
  p=r/f'{k}-declared-held-wide.png';a=Image.open(p).convert('RGB');w.paste(a,(270*x,25));d.text((270*x+3,5),k,fill='white')
 d.text((4,292),'Private stock 1.21.1 occupied-pixel mace extrusion + declared held transforms, shared wide camera and equal model scale; never native framebuffer.',fill='white');w.save(private)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('r',type=Path);p.add_argument('out',type=Path);p.add_argument('private',type=Path);a=p.parse_args();board(a.r,a.out,a.private)
