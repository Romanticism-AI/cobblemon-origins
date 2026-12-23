"""Fourth independent hand-keyed 16-pixel material set. No selector or live mount."""
from argparse import ArgumentParser
from io import BytesIO
import json,sys
from pathlib import Path
from zipfile import ZipFile
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'dec23_drop_identity_review'))
from review import BASE,h,need,raster,png,zip_bytes,silhouette
EXPECTED={'origins:drop_shared_dune_fiber','origins:drop_shared_heat_treated_fiber','origins:drop_f033_magnetite_scale','origins:drop_f069_keystone_nodule','origins:drop_f069_scree_chip','origins:drop_shared_rock_fragment','origins:drop_shared_grainstone','origins:drop_f076_scree_meal','origins:drop_f073_warm_fur','origins:drop_f074_softfelt_tuft'}
def board(rows):
 im=Image.new('RGB',(1350,460),'#202832');d=ImageDraw.Draw(im);font=ImageFont.load_default(size=13)
 d.text((8,5),'ORIGINS · Prior vs newly hand-keyed item texture · 1x / 6x / silhouette · REVIEW ONLY',font=font,fill='#f5e4bd')
 for i,(r,old,new) in enumerate(rows):
  x=10+i%5*270;y=28+i//5*212;d.text((x,y),r['name'],font=font,fill='white')
  for j,(pic,label) in enumerate(((old,'Prior 16'),(new,'Candidate 16'))):
   px=x+j*132;d.text((px,y+21),label,font=font,fill='#dce3df')
   for k,c in enumerate(('#a2a2a2','#34383c')):
    dx=px+k*23;d.rectangle([dx,y+39,dx+17,y+56],fill=c);im.paste(pic,(dx+1,y+40),pic)
   d.rectangle([px+50,y+39,px+67,y+56],fill='#a2a2a2');q=silhouette(pic);im.paste(q,(px+51,y+40),q)
   d.rectangle([px,y+65,px+95,y+160],fill='#44494e');big=pic.resize((96,96),Image.Resampling.NEAREST);im.paste(big,(px,y+65),big)
 return im
def review(prior,source,out):
 need(h(prior.read_bytes())==BASE,'prior exact historical153 resource archive')
 manual=json.loads(source.read_text());need(manual['schema']=='origins/dec23-drop-identity-batch4-manual/1' and manual['unbound'] is True,'source review only')
 need({r['id'] for r in manual['studies']}==EXPECTED and len(manual['studies'])==len(EXPECTED),'exact held roster')
 records=[];rows=[];files={}
 with ZipFile(prior) as z:
  need(len([n for n in z.namelist() if n.startswith('assets/origins_drop/textures/item/') and n.endswith('.png')])==153,'exact prior 153 native textures')
  for r in manual['studies']:
   id=r['id'].split(':')[1];path='assets/origins_drop/textures/item/'+id+'.png';oldraw=z.read(path);old=Image.open(BytesIO(oldraw)).convert('RGBA');need(old.size==(16,16),'exact prior native16')
   model=json.loads(z.read('assets/origins_drop/models/item/'+id+'.json'))
   need('origins_drop:item/'+id in model['textures'].values(),'exact source carrier texture, no model rename')
   new,c=raster(r);need(old.tobytes()!=new.tobytes(),'original alternate raster must differ')
   files[path]=png(new);records.append(dict(id=r['id'],name=r['name'],path=path,priorRGBA=h(old.tobytes()),candidateRGBA=h(new.tobytes()),priorPNG=h(oldraw),candidatePNG=h(files[path]),opaquePixels=c,bounds=list(new.getbbox()),reason=r['reason'],visualApproved=False));rows.append((r,old,new))
 out.mkdir(parents=True,exist_ok=False);overlay=zip_bytes(files);need(zip_bytes(files)==overlay,'reproducible deterministic overlay')
 (out/'TexturePatch-OFF.zip').write_bytes(overlay)
 picture=out/'Review.png';board(rows).save(picture)
 proof=dict(schema='origins/dec23-drop-identity-batch4-review/1',priorResource=BASE,sourceSHA256=h(source.read_bytes()),texturePatchSHA256=h(overlay),boardSHA256=h(picture.read_bytes()),priorTextureCount=153,candidateTextureCount=len(files),priorTextureChanges=0,overlayContainsModels=False,overlayInstallableStandalone=False,mounted=False,nativeClientObserved=False,visualApproved=False,records=records)
 (out/'Proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
 return proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('prior',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(review(a.prior,HERE/'manual.json',a.out),sort_keys=True))
