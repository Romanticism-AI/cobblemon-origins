"""Second independent hand-keyed 16-pixel material set. No selector or live mount."""
from argparse import ArgumentParser
from io import BytesIO
import json,sys
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'dec23_drop_identity_review'))
from review import BASE,h,need,raster,png,zip_bytes,board
EXPECTED={'origins:drop_f030_cloudglass_needle','origins:drop_f048_coiled_fleece',
 'origins:drop_f049_night_pollen','origins:drop_f054_shear_serration','origins:drop_f056_conductive_tuft',
 'origins:drop_f073_scentglass_lens','origins:drop_f086_counterglow_wick','origins:drop_f090_boreweight'}
def review(prior,source,out):
 need(h(prior.read_bytes())==BASE,'prior exact historical153 resource archive')
 manual=json.loads(source.read_text());need(manual['schema']=='origins/dec23-drop-identity-batch2-manual/1' and manual['unbound'] is True,'source review only')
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
 proof=dict(schema='origins/dec23-drop-identity-batch2-review/1',priorResource=BASE,sourceSHA256=h(source.read_bytes()),texturePatchSHA256=h(overlay),boardSHA256=h(picture.read_bytes()),priorTextureCount=153,candidateTextureCount=len(files),priorTextureChanges=0,overlayContainsModels=False,overlayInstallableStandalone=False,mounted=False,nativeClientObserved=False,visualApproved=False,records=records)
 (out/'Proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
 return proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('prior',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(review(a.prior,HERE/'manual.json',a.out),sort_keys=True))
