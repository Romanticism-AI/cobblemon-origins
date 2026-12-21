"""Stock-free render plate and optional private official item sprite scale comparator."""
from PIL import Image,ImageDraw
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha1
from zipfile import ZipFile
from io import BytesIO
NAMES=[('fleece_grounder','F048 Fleece Grounder'),('crag_crest_helm','F064 Crag Crest Helm'),('adderline_sash','F070 Adderline Sash'),('sunleaf_cowl','F079 Sunleaf Cowl')]
def board(r,out):
 im=Image.new('RGB',(1380,1080),'#30343a');d=ImageDraw.Draw(im)
 for x,t in enumerate(['New front','New rear','New declared GUI','Previous native16 / new native32: 96/32/16']):d.text((240*x+4,5),t,fill='white')
 for y,(k,label) in enumerate(NAMES):
  Y=26+y*260;d.text((5,Y),label+' • no previous 3D source',fill='white')
  for x,v in enumerate(['front','rear','gui']):im.paste(Image.open(r/f'{k}_final-{v}.png').convert('RGB').resize((224,224),Image.Resampling.LANCZOS),(240*x,Y+22))
  for n,s in enumerate([k+'_old',k+'_final']):
   a=Image.open(r/s/'icon.png').convert('RGBA')
   for col,bg in enumerate(['#343541','#beb5a4']):
    X=725+325*col;yy=Y+24+n*112;d.rectangle((X,yy,X+320,yy+106),fill=bg)
    for sz,dx in [(96,5),(32,119),(16,171)]:
     q=a.resize((sz,sz),Image.Resampling.NEAREST);im.paste(q,(X+dx,yy+5),q)
 im.save(out)
def private_scale(r,client,out):
 if sha1(client.read_bytes()).hexdigest()!='30c73b1c5da787909b2f73340419fdf13b9def88':raise ValueError('exact stock client')
 im=Image.new('RGB',(900,550),'#30343a');d=ImageDraw.Draw(im)
 with ZipFile(client) as z:
  for i,(k,label) in enumerate(NAMES):
   y=15+i*130;d.text((3,y),label,fill='white');stock=['iron_chestplate','iron_helmet','iron_leggings','iron_helmet'][i]
   s=Image.open(BytesIO(z.read('assets/minecraft/textures/item/'+stock+'.png'))).convert('RGBA')
   a=Image.open(r/(k+'_final')/'icon.png').convert('RGBA')
   for x,n,q in [(200,'Official stock native16',s),(560,'Original candidate 32→16',a)]:
    d.text((x,y),n,fill='white');q=q.resize((16,16),Image.Resampling.NEAREST);big=q.resize((96,96),Image.Resampling.NEAREST)
    im.paste(big,(x,y+22),big);im.paste(q,(x+111,y+22),q)
 im.save(out)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('render_dir',type=Path);p.add_argument('out',type=Path);p.add_argument('--client',type=Path);p.add_argument('--private',type=Path);a=p.parse_args();board(a.render_dir,a.out)
 if a.client and a.private:private_scale(a.render_dir,a.client,a.private)
