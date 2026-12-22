"""Compose all 126 exact regional source-art items into a native *optional* 1.21.1 preview pack.
Original 3D weapon models and flat inventory previews; no client/mount/worn-armor claim."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha1,sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image
WORLD=Path(__file__).resolve().parents[2]
BASIC='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
KIT=('045fbdaf780c616384a96e379fdd20b03301dc43a765080d3a354da971f0a318','47d840c24a292d1529a984f2eb7400811a7c6df0f00c0e43e76b2026012897ea','b9d7806b68f74c9a738e07283ef6a4e0a0cef6b95ad9457316cfafc419a6b004','8f4d222b24f980436f384b16db573541b3a03c76f0bc0534cac9f9688a8132b1','97627058565c623460cb37f7d4515c3c232042acd0f0d3049031742a27f2ccb5','4aed582dba24c864a62dc976d76e2b42c3ee170e918365387f3e7406b368904a','16baf5372dac38109228914edbfca0b681a342f21bc23512d986d18b561196ab','76b0133c10273e1dfb0a71b54eb6e65d66365959f33125cb3561407405357361','cad22a46d43a1459213fde31fa6cf3aa24c249f8aaf7de481e18e479a88c49c0')
GEOM_SHA=('8487a9df965b592c62432c732b71e53976882584ce7ad059405b90144e78ef3b','14b271b54a859b307be951a7d677daaf84485e71135f6a7cee4a0f884d0a11a7','bb8dff859402376796f463d6493c59748a01fc6a7e49e7fc5acef4d916f0cbd0','4181d33490b4aae9239009966c74064bdf1504078138343c0a3c2f4fcc7d24c9','6c134a44a28ec0e9fa95dd157b8a3db941597b0fdec5370831c06c7bb7afd690','6d2d2a138a10c5d1c410c021271683d9de772d1990007980f11081ddfce8ff47','e7c0f5eb05286b9bc2d2e1b80f1e7781784eb71f49b39e02ad83df20ea742dfb','8770e19fa0a96aade6b4be8071e382aed007a43d2880e2e99095551f8421e5bd','310f50670887c61dde26a2e418cdd6d06f6e1596b989900be797f9375e44ff60','98d32d6da0861c9582f13129327ceb100a1be209af0e3c5a1e7e6b393c7a0467')
NS='origins_basic_all_review'
ROOT='assets/'+NS+'/'
def sha(raw):return sha256(raw).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def raw_json(v):return (json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def read(path,pin):r=path.read_bytes();need(sha(r)==pin,'wrong exact input '+path.name);return r
def pixel(raw,size=None):
    im=Image.open(BytesIO(raw)).convert('RGBA')
    if size is not None:need(im.size==(size,size),'wrong native inventory dimensions')
    need(all(a in (0,255) for _,_,_,a in im.getdata()),'non-pixel alpha')
    return sha(im.tobytes()),list(im.size)
def archive(raw):
    z=ZipFile(BytesIO(raw));need(len(z.namelist())==len(set(z.namelist())) and all('..' not in n.split('/') and not n.startswith('/') for n in z.namelist()),'unsafe or duplicate source paths')
    return z
def build(client,kits,geometry,out):
    index_raw=read(WORLD/'equipment/stage33_basic_native_index.json',BASIC);index=json.loads(index_raw)
    rows={r['identity']:r for r in index['rows']};need(len(rows)==126,'wrong basic gear index')
    reserved={key:670000+2*n for n,key in enumerate(sorted(rows))}
    source=json.loads((WORLD/'qa/evidence/Stage33-Signature-Item-Display-Review-Offline.json').read_bytes())
    drop=json.loads((WORLD/'qa/evidence/Stage33-All153-Drop-Art-Review-Offline.json').read_bytes())
    seen={c for p in source['auditedStage33Packs'].values() for c in p['existingSelectors']}
    seen.update(x[k] for x in source['items'] for k in ('modelReservation','fallbackReservation') if x.get(k) is not None)
    seen.update(x[k] for x in drop['items'] for k in ('modelId','fallback'))
    allocated={v+x for v in reserved.values() for x in (0,1)}
    need(not allocated&seen and len(allocated)==252,'reserved basic codes collide with audited selectors')
    assets={};items={}
    for path,pin in zip(kits,KIT,strict=True):
        with archive(read(path,pin)) as z:
            report=json.loads(z.read('Review-Only.json'))
            need(report.get('basicNativeIndexSHA256',report.get('draftNativeIndexSHA256',report.get('basicIndexSHA256')))==BASIC and report['conceptOnly'] and not report['modelCodesAssigned'],'wrong exact source art roster')
            for id,entry in report['items'].items():
                need(id in rows and id not in items and not entry['approvedForEquip'],'wrong exact basic gear identity')
                suffix=id.split(':',1)[1];png=z.read('Sprites16/'+suffix+'.png')
                need(sha(png)==entry['candidatePNG_SHA256'],'changed exact original pixels')
                rgba,size=pixel(png,16);items[id]={'originalPNG':sha(png),'originalRGBA':rgba,'originalSize':size,'png':png}
    need(len(items)==126 and set(rows)==set(items),'incomplete exact basic art')
    models={}
    for path,pin in zip(geometry,GEOM_SHA,strict=True):
      with archive(read(path,pin)) as z:
        review=json.loads(z.read('Review-Only.json'));need(review['basicNativeIndexSHA256']==BASIC and not review['mounted'],'wrong source weapon geometry')
        for id,r in review['models'].items():
            need(id in items and id not in models and rows[id]['slot'] in ('weapon','shield') and r['namedCuboids']>0,'wrong held model source')
            slug=id.split('/')[-1];model=z.read(slug+'/'+slug+'.json');png=z.read(slug+'/'+slug+'.png')
            need(sha(model)==r['files'][slug+'.json'] and sha(png)==r['files'][slug+'.png'],'changed weapon model or atlas')
            native=json.loads(model);need(len(native['elements'])==r['namedCuboids'],'wrong exact cuboid count')
            # Only remap texture resource paths; all vertices, UVs and display transforms remain byte-equivalent values.
            models[id]=(native,png,r['namedCuboids'],sha(model))
    need(len(models)==54 and sum(v[2] for v in models.values())==891,'wrong exact 3D subset')
    carriers={}
    manifest=[]
    stock_raw=client.read_bytes();need(sha1(stock_raw).hexdigest()==CLIENT,'wrong stock 1.21.1 client assets')
    with archive(stock_raw) as stock:
        idle_stock=json.loads(stock.read('assets/minecraft/models/item/shield.json'))
        raising_stock=json.loads(stock.read('assets/minecraft/models/item/shield_blocking.json'))
    def raised_shield(model):
        result={**model,'display':{k:dict(v) for k,v in model['display'].items()}}
        for view in ('thirdperson_righthand','thirdperson_lefthand','firstperson_righthand','firstperson_lefthand'):
            a=idle_stock['display'][view];b=raising_stock['display'][view];pose=result['display'][view]
            pose['rotation']=[round((x+y-z+180)%360-180,3) for x,y,z in zip(pose['rotation'],b['rotation'],a['rotation'])]
            pose['translation']=[round(max(-16,min(16,x+(y-z)*.55)),3) for x,y,z in zip(pose['translation'],b['translation'],a['translation'])]
        return result
    for id,data in sorted(items.items()):
        row=rows[id];suffix=id.split(':',1)[1];carrier=row['nativeCarrierProposal'].split(':',1)[1];code=reserved[id]
        ref=NS+':item/'+suffix
        if id in models:
            model,png,n,old=models[id];p=NS+':item/'+suffix+'_atlas';model={**model,'textures':{k:p for k in model['textures']}}
            tex=ROOT+'textures/item/'+suffix+'_atlas.png';kind='model';texture=png;source_model=old
        else:
            p=NS+':item/'+suffix;model={'parent':'minecraft:item/generated','textures':{'layer0':p}}
            tex=ROOT+'textures/item/'+suffix+'.png';kind='flat';texture=data['png'];n=0;source_model=None
        model_file=ROOT+'models/item/'+suffix+'.json';assets[model_file]=raw_json(model);assets[tex]=texture
        review_icon=ROOT+'textures/item/'+suffix+'_icon_reference.png';assets[review_icon]=data['png']
        blocking=None
        if row['slot']=='shield':
            need(kind=='model','shield held geometry missing');block_model=raised_shield(model)
            block_file=ROOT+'models/item/'+suffix+'_blocking.json';assets[block_file]=raw_json(block_model)
            blocking={'model':ref+'_blocking','file':block_file,'sha256':sha(assets[block_file]),'cuboids':n}
        manifest.append({'blockingPose':blocking,'referenceIconFile':review_icon,'identity':id,'carrier':row['nativeCarrierProposal'],'code':code,'fallback':code+1,'model':ref,
            'modelFile':model_file,'modelSHA256':sha(assets[model_file]),'textureFile':tex,'textureSHA256':sha(texture),
            'sourceOriginalInventoryPNG':data['originalPNG'],'sourceOriginalInventoryRGBA':data['originalRGBA'],'mode':kind,'cuboids':n,'sourceModelSHA256':source_model})
        carriers.setdefault(carrier,[]).append((code,ref,blocking))
    stock_raw=client.read_bytes();need(sha1(stock_raw).hexdigest()==CLIENT,'wrong stock 1.21.1 client assets')
    carrier_receipts={}
    with archive(stock_raw) as stock:
        for carrier,choices in sorted(carriers.items()):
            name='assets/minecraft/models/item/'+carrier+'.json';original=stock.read(name);model=json.loads(original);stock_overrides=model.get('overrides',[])
            need(all('custom_model_data' not in o['predicate'] for o in stock_overrides),'unexpected stock CMD override')
            fallback=NS+':item/fallback/'+carrier;fallback_file=ROOT+'models/item/fallback/'+carrier+'.json'
            assets[fallback_file]=raw_json({k:v for k,v in model.items() if k!='overrides'})
            overrides=list(stock_overrides)
            for code,ref,blocking in sorted(choices):
                overrides.append({'predicate':{'custom_model_data':code},'model':ref})
                if blocking is not None:
                    need(carrier=='shield','foreign blocking model');overrides.append({'predicate':{'custom_model_data':code,'blocking':1},'model':blocking['model']})
                overrides.append({'predicate':{'custom_model_data':code+1},'model':fallback})
                for old in stock_overrides:
                    overrides.append({'predicate':{**old['predicate'],'custom_model_data':code+1},'model':old['model']})
            updated={**model,'overrides':overrides};assets[name]=raw_json(updated)
            carrier_receipts[carrier]={'stockSHA256':sha(original),'fallbackFile':fallback_file,'fallbackSHA256':sha(assets[fallback_file]),'overrideCount':len(overrides),'stockOverrides':stock_overrides}
    need(len(carriers)==6 and len(manifest)==126,'wrong actual carrier count')
    report={'schema':'origins/basic-all-native-preview/1','stockClientSHA1':CLIENT,'basicNativeIndexSHA256':BASIC,'sourceKitArchives':list(KIT),'sourceGeometry':list(GEOM_SHA),
        'reservedAll126':reserved,'auditedKnownStage33Selectors':len(seen),'items':manifest,'carrierReceipts':carrier_receipts,'3dModels':54,'flatModels':72,'cuboids':891,
        'shieldBlockingPoseVariants':9,'shieldBlockingVariantCuboids':188,'nativeShieldBlockingBehaviorObserved':False,'actualWornArmorModels':False,'otherSignaturePackCoInstallAuthorized':False,'nativeClientObserved':False,'mounted':False,'visualApproval':False,'nativeIssuance':False}
    assets['pack.mcmeta']=raw_json({'pack':{'pack_format':34,'description':'ORIGINS all ordinary gear native visual candidate (OFF)'}})
    assets['origins-basic-all-preview.json']=raw_json(report)
    with ZipFile(out,'w') as z:
        for n,data in sorted(assets.items()):
            z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),data,ZIP_DEFLATED,compresslevel=9)
    return report
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 p.add_argument('client',type=Path);p.add_argument('out',type=Path);p.add_argument('--kits',nargs=len(KIT),type=Path,required=True);p.add_argument('--geometry',nargs=len(GEOM_SHA),type=Path,required=True)
 a=p.parse_args();r=build(**vars(a));print(json.dumps({'items':len(r['items']),'carriers':len(r['carrierReceipts']),'cuboids':r['cuboids'],'archiveSHA256':sha(a.out.read_bytes()),'mounted':False},indent=2))
