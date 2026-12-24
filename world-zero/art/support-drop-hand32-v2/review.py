"""Compare original support-root material icons against unchanged historical pack."""
import argparse,hashlib,json
from collections import deque
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from PIL import Image,ImageDraw
from paint import paint,ART as PAINT
PIN='6fae181869f66c2297e415d234a1daa55531c0671a1d715b50e48469d3b6fd30'
HERE=Path(__file__).parent
ART=[(k,n,PAINT[k]) for k,n in [('drop_f061_loam_plate','Loam Plate'),('drop_f061_sprout_amber','Sprout Amber'),('drop_f074_softfelt_tuft','Softfelt Tuft'),('drop_f074_worry_pebble','Worry Pebble')]]
def sha(b):return hashlib.sha256(b).hexdigest()
def check(im):
 assert im.mode=='RGBA' and im.size==(32,32)
 mask={(x,y) for x in range(32) for y in range(32) if im.getpixel((x,y))[3]}
 assert set(im.getchannel('A').getdata())=={0,255}
 x0,y0,x1,y1=im.getbbox();assert min(x0,y0,32-x1,32-y1)>=2
 seen={next(iter(mask))};todo=deque(seen)
 while todo:
  x,y=todo.popleft()
  for q in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
   if q in mask and q not in seen:seen.add(q);todo.append(q)
 assert seen==mask,'disconnected painted silhouette'
 return dict(nativePixels=len(mask),bounds=[x0,y0,x1,y1],palette=len({im.getpixel(p) for p in mask}),rgbaSha256=sha(im.tobytes()))
def main(pack,out):
 assert sha(pack.read_bytes())==PIN,'exact historical visual source'
 out.mkdir(parents=True,exist_ok=True)
 proof={'review':'independent hand-painted support-root native32 item previews, not activation',
        'historicalResourceSha256':PIN,'actualNativeClientApproved':False,
        'changes':['preview PNG only'],'resourcePackChanged':False,'modelSelectorsChanged':False,'mechanicsChanged':False,'images':[]}
 board=Image.new('RGB',(744,884),'#272b2e');d=ImageDraw.Draw(board)
 d.text((14,8),'F061 & F074  |  original hand-painted support drops',fill='#e8e8df')
 d.text((14,25),'Old 16px at left / hand-painted native32 at right / true inventory samples',fill='#bfc5c4')
 with ZipFile(pack) as z:
  for i,(slug,title,rows) in enumerate(ART):
   prior=z.read('assets/origins_drop/textures/item/'+slug+'.png');old=Image.open(BytesIO(prior)).convert('RGBA');assert old.size==(16,16)
   candidate=HERE/(slug+'.png');im=Image.open(candidate).convert('RGBA');assert im.tobytes()==paint(rows).tobytes()
   proof['images'].append(dict(name=title,asset=slug,priorPngSha256=sha(prior),priorRgbaSha256=sha(old.tobytes()),candidatePngSha256=sha(candidate.read_bytes()),**check(im)))
   y=52+i*201;d.text((14,y),title,fill='white')
   for j,(item,label) in enumerate(((old,'Historical 16x16'),(im,'Candidate 32x32'))):
    x=14+j*365;d.text((x,y+17),label,fill='#cccfc8')
    for k,bg in enumerate(('#bbbfba','#414343')):
     u=x+k*126;v=y+36;d.rectangle((u,v,u+119,v+119),fill=bg)
     pix=item.resize((112,112),Image.Resampling.NEAREST);board.paste(pix,(u+4,v+4),pix)
    d.rectangle((x+258,y+36,x+331,y+155),fill='#999b94')
    sample=item.resize((16,16),Image.Resampling.NEAREST);board.paste(sample,(x+272,y+48),sample);d.text((x+265,y+67),'16 px',fill='#272b2e')
    board.paste(item,(x+268,y+85),item);d.text((x+261,y+120),'native',fill='#272b2e')
   d.line((14,y+174,729,y+174),fill='#4d5355')
 board.save(out/'Support-Drop-Hand32-Review.png')
 (out/'review.json').write_text(json.dumps(proof,indent=2)+'\n')
 print('PASS four exact original native32 RGBA sources, connected silhouettes, transparent margins, unmodified prior pack hash, independent review only')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('prior',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();main(a.prior,a.out)
