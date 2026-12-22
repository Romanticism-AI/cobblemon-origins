"""Reconstruct byte-exact historical all153 archive from independent original sources and exact QA receipt."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256,sha1
from importlib.util import spec_from_file_location,module_from_spec
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from PIL import Image
HERE=Path(__file__).resolve().parent;ART=HERE.parent
RECEIPT='52ccd291e0279a7ebc75957aa5a4f9378f3a69168bbfc4b6de10feee7501fd8e';ARCHIVE='b4afca28bcf134899ea2d2b514e3281b1e3fbe66b5826b0b3e234a24e140e137';CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
sha=lambda r:sha256(r).hexdigest()
def need(v,msg):
 if not v:raise ValueError(msg)
def reconstruct(catalog,client,out):
 path=ART.parent/'qa/evidence/Stage33-All153-Drop-Art-Review-Offline.json';raw=path.read_bytes();need(sha(raw)==RECEIPT and sha(catalog.read_bytes())==CAT,'exact receipt and catalog');e=json.loads(raw);need(e['packSHA256']==ARCHIVE and e['reviewOnly'] and e['coInstallUnverified'] and not e['nativeIssuance'],'exact historical OFF review')
 spec=spec_from_file_location('original_drop_builder',ART/'stage33_drop_pack_review/build.py');m=module_from_spec(spec);spec.loader.exec_module(m)
 signed,_=m.source_rasters(catalog);early,_=m.early_audit(ART/'early_drop_proposal_art/manual.json',catalog);early={p['name']:im for _,im,p in early};prior=m.prior_images();manual=json.loads((ART/'proposal_drop_identity_hand32/manual.json').read_text());new={}
 for s in manual['studies']:
  a=s['art'];im=Image.new('RGBA',(32,32));need(len(a['rows'])==32,'grid height')
  for y,row in enumerate(a['rows']):
   need(len(row)==32,'grid width')
   for x,c in enumerate(row):
    if c!='.':im.putpixel((x,y),tuple(bytes.fromhex(a['palette'][c][1:]))+(255,))
  need(sha(im.tobytes())==a['rgbaSHA256'],'exact original native32 raw raster');new[s['label']]=im
 files={};overrides=[];fallback={'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/prismarine_crystals'}};
 need(sha1(client.read_bytes()).hexdigest()=='30c73b1c5da787909b2f73340419fdf13b9def88','exact stock client')
 with ZipFile(client) as stock:files[m.ROOT+'models/item/base_prismarine_crystals.json']=stock.read(m.VANILLA)
 need(json.loads(files[m.ROOT+'models/item/base_prismarine_crystals.json'])==fallback,'exact stock fallback')
 for r in e['items']:
  label=r['label'];status=r['sourceStatus'];path=r['modelPath'];stem=r['identity'].split(':')[1];code=r['modelId'];im=signed[label] if r['origin']=='canonical' else new[label] if status=='new hand32 preferred study' else prior[label] if status=='prior native16 retained' else early[label]
  b=m.png(im);need(sha(b)==r['pngSha256'] and sha(im.tobytes())==r['rgbaSha256'] and im.size==(r['size'],r['size']),'exact historical chosen PNG and pixels '+label)
  files[m.ROOT+'textures/item/'+stem+'.png']=b;files[m.ROOT+'models/item/'+stem+'.json']=m.enc({'parent':'minecraft:item/generated','textures':{'layer0':path}})
  overrides.extend([{'predicate':{'custom_model_data':code},'model':path},{'predicate':{'custom_model_data':code+1},'model':m.FALLBACK}])
 files[m.VANILLA]=m.enc({**fallback,'overrides':overrides});files['pack.mcmeta']=m.enc({'pack':{'pack_format':34,'description':'ORIGINS stage33 153 drop visual REVIEW only - independent optional pack'}})
 report={k:v for k,v in e.items() if k not in ('packSHA256','stockFreeHtmlSHA256','archiveBytes','actualTextureReviewHeldCount')};files['origins-stage33-drop-review.json']=m.enc(report);need(len(files)==310,'exact historical file count')
 with ZipFile(out,'x') as z:
  for n,v in sorted(files.items()):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
 need(sha(out.read_bytes())==ARCHIVE and out.stat().st_size==e['archiveBytes'],'whole historical ZIP digest/size mismatch: '+sha(out.read_bytes()));return ARCHIVE
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('client',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(reconstruct(a.catalog,a.client,a.out))
