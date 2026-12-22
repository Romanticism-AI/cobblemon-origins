"""Exact source icon contact sheets at true slot scale and original pixel scale; no client footage."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
import json,math

def boards(pack,out):
 out.mkdir(exist_ok=False,parents=True)
 with ZipFile(pack) as z:
  doc=json.loads(z.read('origins-complete-visual-review.json'));sig=json.loads(z.read('origins-stage33-signature-native-review.json'));basic=json.loads(z.read('origins-basic-all-preview.json'));drop=json.loads(z.read('origins-stage33-drop-review.json'));held={x['identity'] for x in sig['items'] if not x['selected']};modes={r['identity']:r['mode'] for r in sig['items']+basic['items']};
  groups={'basic':[], 'signature':[], 'drop':[]}
  for r in doc['items']:groups['basic' if r['identity'].startswith('origins_equipment:') else 'signature' if r['identity'].startswith('origins_signature:') else 'drop'].append(r)
  font=lambda n,b=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
  for group,items in groups.items():
   items=sorted(items,key=lambda r:r['identity']);cols=5;cw,ch=276,108;W,H=cols*cw+24,math.ceil(len(items)/cols)*ch+105;board=Image.new('RGB',(W,H),'#25333b');d=ImageDraw.Draw(board)
   d.text((12,12),'ORIGINS / '+group.upper()+' source inventory art • '+str(len(items))+' exact references',font=font(23,True),fill='#f5e6d1');d.text((12,42),'16px downsampled slot on light/dark • 64px nearest preview (4×16 or 2×32) • 3D items show their source reference, not rendered geometry',font=font(13),fill='#ccdbd5')
   d.text((12,63),'Review only: historical source pixels unchanged; existing visual holds are NOT approvals. No native client screenshot.',font=font(12),fill='#e7cfa9')
   for j,r in enumerate(items):
    x=12+j%cols*cw;y=92+j//cols*ch;im=Image.open(BytesIO(z.read(r['iconFile']))).convert('RGBA');d.rectangle((x,y,x+266,y+101),fill='#394951',outline='#65777c')
    label=r['label'];line=label
    while d.textlength(line,font=font(11,True))>252:line=line[:-1]
    if line!=label:line=line[:-1]+'…'
    d.text((x+5,y+3),line,font=font(11,True),fill='#f4e6c9')
    for k,col in enumerate(('#c6c4b8','#2c353a')):
     xx=x+8+35*k;d.rectangle((xx,y+28,xx+28,y+56),fill=col);icon=im.resize((16,16),Image.Resampling.NEAREST);board.paste(icon,(xx+6,y+34),icon)
    big=im.resize((im.width*4,im.height*4),Image.Resampling.NEAREST)
    # Native32 shown 2x within identical display cell; retains all native pixels.
    if big.width>64:big=im.resize((64,64),Image.Resampling.NEAREST)
    d.rectangle((x+99,y+24,x+171,y+96),fill='#52616a');board.paste(big,(x+103,y+28),big)
    hold=r.get('historicalQualityHold');mode=modes.get(r['identity'],'flat');d.text((x+180,y+28),f'{im.width} px',font=font(11),fill='#d8e4db');d.text((x+180,y+43),mode.upper(),font=font(10),fill='#d8e4db');d.text((x+180,y+57),'HOLD' if hold else 'REVIEW',font=font(10,True),fill='#ffc495' if hold else '#bdcbbb');d.text((x+8,y+63),str(r['code']),font=font(10),fill='#b2c6c8')
   board.save(out/(group+'-contact.png'))
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('pack',type=Path);p.add_argument('out',type=Path);a=p.parse_args();boards(a.pack,a.out)
