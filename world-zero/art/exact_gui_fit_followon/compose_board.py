"""Compose stock-free archived/corrected same-scale GUI renders and a distinct held/preview view."""
from PIL import Image,ImageDraw
from pathlib import Path
from argparse import ArgumentParser
def compose(ref,top,out):
 b=Image.new('RGB',(780,600),'#30343a');d=ImageDraw.Draw(b)
 d.text((10,5),'Archived GUI / corrected GUI / unchanged held or exact front',fill='white')
 for i,(s,l) in enumerate([('topknot_pendant','Topknot Pendant: upper loop clip repaired, authored face revealed'),('stonefist_gauntlets_pair','Stonefist pair: Blockbench display only, never a held alias')]):
  y=i*280+28;d.text((4,y),l,fill='white')
  for j,(v,f) in enumerate([('old','gui'),('new','gui'),('new','declared-held' if i==0 else 'front')]):
   a=Image.open((top if i==0 and v=='new' else ref)/f'{s}_{v}-{f}.png').convert('RGB');b.paste(a,(j*260,y+15))
 b.save(out)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('reference',type=Path);p.add_argument('topknot',type=Path);p.add_argument('out',type=Path);a=p.parse_args();compose(a.reference,a.topknot,a.out)
