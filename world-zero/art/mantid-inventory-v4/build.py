"""Original hand-keyed 32px paired crescent sickles; optional flat identity.
Only inventory icon review, no dual-hand behavior or slot changes.
"""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
P={'d':'344738','s':'54734b','m':'749350','h':'a7bdb0','w':'e6f0cb','g':'a78b59','l':'77563c','t':'4b3c37'}
# One crescent hand-keyed at full native32 height, mirror exactly with a
# deliberate two-column gap. Concave ivory blade/faceted dark chitin spine;
# 10-row brown grip and brass collar so handheld sickles read at slot scale.
R=[(2,8,'dddd'),(3,5,'ddwwwhmd'),(4,3,'ddwwwwhhmd'),(5,2,'dwwwhddwhhmd'),(6,2,'dwwhd..dwhhmd'),(7,2,'dwhd...dwwhmd'),(8,2,'dhd....dwwhmd'),(9,3,'dd....dwwhmd'),(10,9,'dwwhmd'),(11,9,'dwwhmd'),(12,9,'dwwhmd'),(13,9,'dwwhmd'),(14,8,'dwwhmd'),(15,8,'dwhmd'),(16,7,'dwhmd'),(17,7,'dmggd'),(18,7,'dggld'),(19,7,'dllld'),(20,8,'dltld'),(21,8,'dllld'),(22,8,'dltld'),(23,9,'dllld'),(24,9,'dltld'),(25,9,'dllld'),(26,10,'dltld'),(27,10,'dllld'),(28,10,'dggld'),(29,11,'dddd')]
def make():
 a=Image.new('RGBA',(32,32));
 for y,x,row in R:
  for i,k in enumerate(row):
   if k=='.':continue
   xx=x+i;assert xx<16;v=(*bytes.fromhex(P[k]),255);a.putpixel((xx,y),v);a.putpixel((31-xx,y),v)
 return a
def h(v):return sha256(v).hexdigest()
def build(prior,out):
 out.mkdir(parents=True,exist_ok=False);old=Image.open(prior).convert('RGBA');assert h(old.tobytes())=='a33fc01fb2334333a810279ed928bfa95065bc542bf37235e5f10c0330ac2387';a=make();pts={(x,y)for y in range(32)for x in range(32)if a.getpixel((x,y))[-1]};components=[]
 while pts:
  q=[pts.pop()];n=1
  while q:
   x,y=q.pop()
   for dx in (-1,0,1):
    for dy in (-1,0,1):
     p=x+dx,y+dy
     if p in pts:pts.remove(p);q.append(p);n+=1
  components.append(n)
 assert len(components)==2 and components[0]==components[1] and a.getbbox()==(2,2,30,30) and set(a.getchannel('A').tobytes())=={0,255}
 raw=BytesIO();a.save(raw,'PNG');png=raw.getvalue();(out/'inventory32.png').write_bytes(png);proof=dict(schema='origins/mantid-inventory-v4/1',identity='origins_signature:f054/mantid_sickles',priorRGBA=h(old.tobytes()),candidateRGBA=h(a.tobytes()),candidatePNG=h(png),bounds=a.getbbox(),components=components,visualApproved=False,selectorAssigned=False,productionMounted=False);p=(json.dumps(proof,indent=2,sort_keys=True)+'\n').encode();(out/'Proof.json').write_bytes(p)
 with ZipFile(out/'Mantid-Inventory-V4-OFF.zip','x')as z:
  for k,b in [('Proof.json',p),('review-only/inventory32.png',png)]:i=ZipInfo(k,(2026,1,1,0,0,0));i.compress_type=ZIP_DEFLATED;z.writestr(i,b,compresslevel=9)
 im=Image.new('RGB',(620,330),'#29323b');d=ImageDraw.Draw(im);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
 for i,(label,src)in enumerate([('Selected prior',old),('V4 full-height pair',a)]):
  x=i*310;d.text((x+10,10),label,font=ft,fill='white');d.rectangle((x+10,40,x+201,231),fill='#797970');u=src.resize((192,192),Image.Resampling.NEAREST);im.paste(u,(x+10,40),u)
  for j,c in enumerate(('#b9b7b0','#30313b')):
   xx=x+10+j*50;d.rectangle((xx,244,xx+40,284),fill=c);u=src.resize((16,16),Image.Resampling.NEAREST);im.paste(u,(xx+12,256),u)
 im.save(out/'Review.png');return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('prior',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(build(a.prior,a.out),sort_keys=True))
