"""Optional six-item Java 1.21.1 art pack, exact registry ids, no issuing functions."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json

import signature_common_inventory_review as common
import signature_rare_inventory_review as rare

REPORT='c644d732cc456375019f3dc7ff3d8e2d4ae10c8ce2c958407f699e4a6a6faa1e'
ROOT='assets/origins_drop/'
VANILLA='assets/minecraft/models/item/prismarine_crystals.json'
FALLBACK='origins_drop:item/base_prismarine_crystals'
ART={**{k:(common,v) for k,v in common.ART.items()},**{k:(rare,v) for k,v in rare.ART.items()}}
KEYS={
 'glacial_shard':'origins:drop_shared_glacial_shard',
 'ironstone_chip':'origins:drop_shared_ironstone_chip',
 'dusk_soot':'origins:drop_f075_dusk_soot',
 'scentstone_nodule':'origins:drop_f028_scentstone_nodule',
 'magnetite_scale':'origins:drop_f033_magnetite_scale',
 'hollow_hornstone':'origins:drop_f075_hollow_hornstone',
}
def digest(raw):return sha256(raw).hexdigest()
def require(ok,why):
    if not ok:raise ValueError(why)
def enc(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode()

def build(report):
    require(digest(report)==REPORT,'Exact structural Drop Item Registry report required')
    source=json.loads(report);rows={r['identity']:r for r in source['descriptors']}
    require(source['runtimeEnabled'] is False and source['artAssigned'] is False and set(KEYS)==set(ART),'Wrong provisional review scope')
    files={};overrides=[];proof=[]
    base={'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/prismarine_crystals'}}
    files[ROOT+'models/item/base_prismarine_crystals.json']=enc(base)
    for key,identity in KEYS.items():
        row=rows[identity];mod,spec=ART[key]
        require(row['origin']=='canonical' and row['carrier']=='minecraft:prismarine_crystals' and row['label']==spec['name'],'Identity art mismatch')
        model=row['modelId'];fallback=row['reservedFallbackThreshold']
        path=row['prospectiveArtPath'];require(fallback==model+1 and path=='origins_drop:item/'+identity.split(':',1)[1],'Reserved selector conflict')
        stem=path.split(':item/',1)[1]
        files[ROOT+'textures/item/'+stem+'.png']=mod.png(mod.image(key))
        files[ROOT+'models/item/'+stem+'.json']=enc({'parent':'minecraft:item/generated','textures':{'layer0':path}})
        overrides.extend(({'predicate':{'custom_model_data':model},'model':path},
                          {'predicate':{'custom_model_data':fallback},'model':FALLBACK}))
        proof.append({'key':key,'identity':identity,'model':model,'fallback':fallback,'rawRGBA':spec['sha']})
    values=[o['predicate']['custom_model_data'] for o in overrides]
    require(len(values)==len(set(values))==12,'Overlapping reserved thresholds')
    base={**base,'overrides':sorted(overrides,key=lambda o:o['predicate']['custom_model_data'])}
    files[VANILLA]=enc(base)
    files['pack.mcmeta']=enc({'pack':{'pack_format':34,'description':'ORIGINS six signature drop art REVIEW - optional client only'}})
    files['origins-signature-drop-review.json']=enc({'schema':'origins/signature-drop-art-review/1','sourceReportSha256':REPORT,
      'artApproval':False,'productionMounted':False,'nativeIssuance':False,'unknownCodesFallback':True,'icons':proof})
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()

def selected(overrides,model):
    current=None
    for o in overrides:
        if model>=o['predicate']['custom_model_data']:current=o['model']
    return current

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('report',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    raw=build(a.report.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(digest(raw))
