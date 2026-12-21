"""Complete *optional* Stage II flat-drop model review for Minecraft Java 1.21.1.

A historical and fresh runtime collision audit is mandatory. The output is a
client-only preview; no drop commands, item issuing, loot probabilities,
installation, or visual approval is part of this builder.
"""
from argparse import ArgumentParser
from hashlib import sha1, sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
ART=HERE.parent
WORLD=ART.parent
sys.path.insert(0,str(WORLD/'qa'))
sys.path.insert(0,str(WORLD/'wildlife'))
from verify_current_registry_compatibility import verify as verify_runtime
from drop_item_registry import Registry, CARRIER_MODEL, CARRIER
from audit_coverage import audit, render, glyph, DROP_STUDIES

CLIENT_SHA1='30c73b1c5da787909b2f73340419fdf13b9def88'
ROOT='assets/origins_drop/'
FALLBACK='origins_drop:item/base_prismarine_crystals'
EXPECTED_BASE={'parent':'minecraft:item/generated','textures':{'layer0':'minecraft:item/prismarine_crystals'}}


def require(ok,message):
    if not ok:raise ValueError(message)


def enc(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode()


def sha(raw):return sha256(raw).hexdigest()


def png(im):
    b=BytesIO();im.save(b,'PNG');return b.getvalue()


def selected(overrides,model):
    result=None
    for row in overrides:
        if model>=row['predicate']['custom_model_data']:result=row['model']
    return result


def signed_images(catalog):
    coverage=audit(catalog)
    quality=json.loads((HERE/'quality_holds.json').read_text());require(quality['schema']=='origins/signed-drop-art-quality-holds/1','unrecognized quality review')
    holds=quality['holds'];require(set(holds)<={row['name'] for row in coverage['items']} and all(type(v) is str and v for v in holds.values()),'invalid exact visual hold')
    manual={x['study']:x for x in json.loads((HERE/'manual.json').read_text())['studies']}
    materials={x['study']:x for x in json.loads((ART/'material_native_alternatives/manual.json').read_text())['studies']}
    pixel={x[0]:(x[2],x[3]) for x in DROP_STUDIES}
    result={}
    for row in coverage['items']:
        src,study=row['source'],row['study']
        if src=='signed_drop_native16_candidates/manual.json':im=render(manual[study])
        elif src=='material_native_alternatives/manual.json':im=render(materials[study])
        elif src=='pixel_studio_drops.py':im=glyph(*pixel[study])
        else:raise ValueError('unrecognized audited art source '+src)
        require(im.size==(16,16) and im.mode=='RGBA' and sha(im.tobytes())==row['rgbaSha256'],'exact art raster changed')
        result[row['name'],row['category']]=(im,{**row,'qualityHold':holds.get(row['name'])})
    require(len(result)==136,'all exact signed material identities require a raster')
    return coverage,result


def assemble(base_bytes,items,art,context):
    """Independent serializer exercised with controlled fixture item descriptors."""
    base=json.loads(base_bytes);require(base==EXPECTED_BASE,'unexpected official stock carrier model')
    files={ROOT+'models/item/base_prismarine_crystals.json':base_bytes}
    overrides,receipt=[],[];reserved=set();selected_keys=set();all_models=set()
    for item in sorted(items,key=lambda i:i.model):
        require(type(item.model) is int and 0<item.model<2**24-1,'nonexact model reservation')
        require(item.model not in reserved and item.model+1 not in reserved,'model/sentinel collision')
        reserved.update((item.model,item.model+1));all_models.add(item.model)
        if item.origin!='canonical':continue
        key=(item.label,item.category)
        require(key not in selected_keys and key in art,'missing or duplicate exact signed art')
        selected_keys.add(key);im,proof=art[key]
        stem=item.identity.split(':',1)[1];path='origins_drop:item/'+stem
        require(item.identity.startswith('origins:drop_') and path==item.future_model and '/' not in stem and '..' not in stem,'wrong model identity')
        require(im.size==(16,16) and im.mode=='RGBA' and sha(im.tobytes())==proof['rgbaSha256'],'incorrect source raster')
        texture=ROOT+'textures/item/'+stem+'.png';model=ROOT+'models/item/'+stem+'.json'
        require(texture not in files and model not in files,'duplicate asset')
        files[texture]=png(im);files[model]=enc({'parent':'minecraft:item/generated','textures':{'layer0':path}})
        overrides.extend(({'predicate':{'custom_model_data':item.model},'model':path},
                          {'predicate':{'custom_model_data':item.model+1},'model':FALLBACK}))
        receipt.append({'identity':item.identity,'label':item.label,'category':item.category,'modelId':item.model,
                        'fallback':item.model+1,'rgbaSha256':proof['rgbaSha256'],'source':proof['source'],'study':proof['study'],
                        'sourceStatus':proof['status'],'qualityHold':proof.get('qualityHold'),'visualApproval':False})
    require(selected_keys==set(art),'unmatched art identity')
    values=[o['predicate']['custom_model_data'] for o in overrides]
    require(values==sorted(set(values)),'nonmonotonic selectors')
    for item in items:
        result=selected(overrides,item.model)
        if item.origin=='canonical':require(result==item.future_model and selected(overrides,item.model+1)==FALLBACK,'selector leakage')
        else:require(result is None or result==FALLBACK,'proposal-only identity accidentally rendered')
    require(selected(overrides,0) is None and selected(overrides,2**24-1) in (None,FALLBACK),'stock fallback leakage')
    files[CARRIER_MODEL]=enc({**base,'overrides':overrides})
    files['pack.mcmeta']=enc({'pack':{'pack_format':34,'description':'ORIGINS / Stage II signed drop icons / visual review ONLY'}})
    files['origins-signed-drop-review.json']=enc({'schema':'origins/full-signed-drop-art-review/1',**context,
      'artApproval':False,'productionMounted':False,'nativeIssuance':False,'nativeClientLaunched':False,
      'unknownCodesFallback':True,'icons':receipt,'modelCount':len(receipt)+2,'overrideCount':len(overrides)})
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,b in sorted(files.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),b,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


def build(catalog,historical,fresh,client):
    raw=catalog.read_bytes();old=historical.read_bytes();new=fresh.read_bytes()
    compatibility=verify_runtime(raw,old,new)
    require(compatibility['newRegistryAuthority'] is False,'unreviewed compatibility context')
    stock=client.read_bytes();require(sha1(stock).hexdigest()==CLIENT_SHA1,'exact official stock client jar required')
    with ZipFile(BytesIO(stock)) as z:base=z.read(CARRIER_MODEL)
    registry=Registry(raw,old);coverage,art=signed_images(catalog)
    require(len(registry.items)==153 and sum(i.origin=='canonical' for i in registry.items.values())==136,'signed identity count changed')
    return assemble(base,list(registry.items.values()),art,{'catalogSha256':sha(raw),'historicalRuntimeSha256':sha(old),
        'currentRuntimeSha256':sha(new),'stockClientSha1':CLIENT_SHA1,'sourceCoverage':coverage['candidateSourceLabels'],
        'proposalOnlyCount':17,'heldIconCount':sum(v[1].get('qualityHold') is not None for v in art.values()),'carrier':CARRIER,'notAnInstallInstruction':True})

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('catalog','historical','fresh','client','out'):p.add_argument(n,type=Path)
    a=p.parse_args();raw=build(a.catalog,a.historical,a.fresh,a.client)
    with a.out.open('xb') as f:f.write(raw)
    print(sha(raw))
