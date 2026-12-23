from pathlib import Path
from argparse import ArgumentParser
from PIL import Image,ImageFont,ImageDraw
import json
def make(out):
 p=json.loads((out/'Proof.json').read_text())['results'];rows=[(r,k,v)for r in p for k,v in r['targetContexts'].items()];im=Image.new('RGB',(1350,645),'#1e2730');d=ImageDraw.Draw(im)
 def txt(x,y,t,n,b=False):d.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',n),fill='#eee3cc')
 txt(18,12,'SELECTED SIGNATURE POSE MARGINS · REVIEW ONLY',28,True);txt(18,51,'Same geometry, same atlas, same selected inventory art. Only five specific display placements adjusted.',17)
 for i,(r,k,v) in enumerate(rows):
  x=15+i*267;key=r['identity'].split('/')[-1];txt(x,91,key.replace('_',' ').title(),17,True);txt(x,115,k.upper(),14,True)
  for z,folder in enumerate(('prior-renders','renders')):
   y=145+z*218;d.rounded_rectangle((x,y,x+250,y+205),radius=5,fill='#303943');txt(x+8,y+7,'PRIOR'if z==0 else'MARGIN CANDIDATE',13,True)
   a=Image.open(out/key/folder/(k+'.png')).convert('RGBA');a.thumbnail((183,183),Image.Resampling.LANCZOS);im.paste(a,(x+34,y+20),a)
  txt(x,572,f"Margin {v['priorMargin']:.3f} → {v['candidateMargin']:.3f}",15,True)
 txt(18,606,'Exact actual native ItemTransform matrices applied in offline studio; prior Boulder Mace fixed cut at upper frame. No installation.',15)
 im.save(out/'Pose-Comparison.png')
if __name__=='__main__':
 a=ArgumentParser();a.add_argument('out',type=Path);make(a.parse_args().out)
