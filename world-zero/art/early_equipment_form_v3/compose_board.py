"""Stock-free integer-scale inventory and actual offline model comparison."""
from PIL import Image,ImageDraw
from pathlib import Path
from argparse import ArgumentParser
def board(r,out):
 im=Image.new('RGB',(1300,1032),'#30323a');d=ImageDraw.Draw(im)
 for y,(k,label) in enumerate([('rift_scepter','F007 Rift Scepter'),('harmony_ribbon','F010 Harmony Ribbon'),('nightglass_visor','F013 Nightglass Visor')]):
  Y=42+260*y;d.text((7,Y),label,fill='white');old=k+'_v2';new=k+'_final'
  for x,(s,v) in enumerate([(old,'front'),(new,'front'),(new,'rear'),(old,'gui'),(new,'gui')]):
   a=Image.open(r/f'{s}-{v}.png').convert('RGB').resize((192,192),Image.Resampling.LANCZOS);im.paste(a,(x*192,Y+24))
  for n,s in enumerate([old,new]):
   a=Image.open(r/s/'icon.png').convert('RGBA');q=a.resize((32,32),Image.Resampling.NEAREST);v=a.resize((16,16),Image.Resampling.NEAREST);big=a.resize((64,64),Image.Resampling.NEAREST)
   d.rectangle((976,Y+28+95*n,1290,Y+117+95*n),fill='#3c3d42');d.rectangle((1128,Y+28+95*n,1290,Y+117+95*n),fill='#bdb6a7')
   for base in [980,1132]:
    im.paste(big,(base+4,Y+41+95*n),big);im.paste(q,(base+84,Y+37+95*n),q);im.paste(v,(base+126,Y+43+95*n),v)
 for x,t in enumerate(['Previous front','New front','New rear','Previous GUI','New GUI','Inventory old / new: 64, 32, 16 (dark / light)']):d.text((192*x+4,8),t,fill='white')
 d.text((4,828),'Declared held transform (isolated, no hand or client). Visor has no held pose; corrected GUI shown above.',fill='white')
 for x,k in enumerate(['rift_scepter_v2','rift_scepter_final','harmony_ribbon_v2','harmony_ribbon_final']):
  a=Image.open(r/f'{k}-declared-held.png').convert('RGB').resize((176,176),Image.Resampling.LANCZOS);im.paste(a,(x*255,845));d.text((x*255+4,846),k.replace('_final',' new').replace('_v2',' old'),fill='white')
 im.save(out)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('render_dir',type=Path);p.add_argument('output',type=Path);a=p.parse_args();board(a.render_dir,a.output)
