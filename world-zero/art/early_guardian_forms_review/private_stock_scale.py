"""Private stock visual reference only: signed official mace sprite occupied pixel extrusion and pose."""
from pathlib import Path
from hashlib import sha1
from zipfile import ZipFile
from io import BytesIO
from PIL import Image
from argparse import ArgumentParser
import json
def prepare(client,out):
 if sha1(client.read_bytes()).hexdigest()!='30c73b1c5da787909b2f73340419fdf13b9def88':raise ValueError('exact 1.21.1 client')
 out.mkdir();faces=('north','east','south','west','up','down')
 with ZipFile(client) as z:
  raw=z.read('assets/minecraft/textures/item/mace.png');im=Image.open(BytesIO(raw)).convert('RGBA')
  if im.size!=(16,16):raise ValueError('exact stock mace grid')
  pose=json.loads(z.read('assets/minecraft/models/item/handheld_mace.json'))['display']
  base=json.loads(z.read('assets/minecraft/models/item/generated.json'))['display'];pose={**base,**pose};pose['gui']={'rotation':[0,180,0],'translation':[0,0,0],'scale':[1,1,1]}
  parts=[]
  for y in range(16):
   for x in range(16):
    if im.getpixel((x,y))[3]==0:continue
    uv=[x+.125,y+.125,x+.875,y+.875]
    parts.append({'from':[x,15-y,7.5],'to':[x+1,16-y,8.5],'faces':{f:{'uv':uv,'texture':'#atlas'} for f in faces}})
  model={'display':pose,'elements':parts}
  (out/'model.json').write_text(json.dumps(model,indent=2)+'\n');(out/'atlas.png').write_bytes(raw)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('client',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prepare(a.client,a.out)
