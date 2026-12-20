"""One proposal-only F004 visual extension to the six canonical review pack."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from PIL import Image
import json,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from signature_drop_resource_review import REPORT,ROOT,VANILLA,FALLBACK,selected,enc
BASE='69d07d33103adad0b0518df69df5d11dadf4ff0ffb687a124597a39441754ec1'
KEY='origins:drop_f004_colored_feather'
MODEL=642018
PATH='origins_drop:item/drop_f004_colored_feather'
PIXELS='7363314166a1c0e19f739eed1d2566c837f5b76715af68ee0e35caa377e1cd10'
def sha(raw):return sha256(raw).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def pixels():
    j=json.loads((P/'colored_feather_source.json').read_text())
    need(j['size']==16 and len(j['rows'])==16,'Wrong manual grid')
    im=Image.new('RGBA',(16,16))
    for y,row in enumerate(j['rows']):
        need(len(row)==16,'Clipped hand-authored row')
        for x,c in enumerate(row):
            if c!='.':im.putpixel((x,y),tuple(bytes.fromhex(j['palette'][c]))+(255,))
    need(sha(im.tobytes())==PIXELS and list(im.getbbox())==[2,1,15,15],'Changed manual pixels')
    b=BytesIO();im.save(b,'PNG');return b.getvalue()

def build(base,registry):
    need(sha(base)==BASE and sha(registry)==REPORT,'Exact base and reviewed registry needed')
    row=next(r for r in json.loads(registry)['descriptors'] if r['identity']==KEY)
    need((row['origin'],row['label'],row['carrier'],row['modelId'],row['reservedFallbackThreshold'],row['prospectiveArtPath'])
         ==('proposal_only','Colored Feather','minecraft:prismarine_crystals',MODEL,MODEL+1,PATH),
         'Drop identity is not the reviewed proposal')
    with ZipFile(BytesIO(base)) as z:files={n:z.read(n) for n in z.namelist()}
    old=dict(files);model=json.loads(files[VANILLA]);prior=model['overrides']
    old_codes={o['predicate']['custom_model_data'] for o in prior}
    need(MODEL not in old_codes and MODEL+1 not in old_codes,'Reserved selector conflict')
    needle=[{'predicate':{'custom_model_data':MODEL},'model':PATH},
            {'predicate':{'custom_model_data':MODEL+1},'model':FALLBACK}]
    model['overrides']=sorted(prior+needle,key=lambda o:o['predicate']['custom_model_data'])
    # Ensure every threshold except the one isolated proposed model behaves exactly the same.
    samples={0,MODEL-1,MODEL,MODEL+1,MODEL+2}
    for v in old_codes:samples.update((v-1,v,v+1))
    for k in samples:
        need(selected(model['overrides'],k)==(PATH if k==MODEL else selected(prior,k)),'Unrelated selector changed')
    files[VANILLA]=enc(model)
    files[ROOT+'textures/item/drop_f004_colored_feather.png']=pixels()
    files[ROOT+'models/item/drop_f004_colored_feather.json']=enc({'parent':'minecraft:item/generated','textures':{'layer0':PATH}})
    # Retain existing canonical evidence intact and add a separate, unambiguously proposed art record.
    files['origins-colored-feather-proposal.json']=enc({'identity':KEY,'model':MODEL,'rawRGBA':PIXELS,
       'origin':'proposal_only','artApproval':False,'productionMounted':False,'nativeIssuance':False,
       'sourceRegistry':REPORT,'fallback':MODEL+1})
    meta=json.loads(files['pack.mcmeta']);meta['pack']['description']='ORIGINS six canonical + one proposed drop visual REVIEW only'
    files['pack.mcmeta']=enc(meta)
    need({k for k in old if old[k]!=files[k]}=={VANILLA,'pack.mcmeta'},'Existing art changed')
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','registry','out'):p.add_argument(k,type=Path)
    a=p.parse_args();data=build(a.base.read_bytes(),a.registry.read_bytes())
    with a.out.open('xb') as f:f.write(data)
    print(sha(data))
