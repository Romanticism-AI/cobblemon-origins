"""Extend exact seven-icon proposal review without changing native issuance."""
import argparse,json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
from PIL import Image
import extend_drop_review as prev
BASE='a617a7bb267aec64baae78ce6407d28d5c993a4dd62ab09f9ca2dfcccfc7916f'
SOURCE=Path(__file__).with_name('material_drop_sources.json')
SPECS={
    'drop_f001_basalt_knuckle':('Basalt Knuckle',642006,'421c887f4b21ef8f6b2fe6aef8d1d3b8cc82f70e6fe3652f487c96de5efd4ce2',101,[1,2,14,14]),
    'drop_f005_psyduck_bill':('Psyduck Bill',642022,'98d97fc0a15127f8c0febd167b0dce52a9bf6ba97617459bdd49e0537919a93b',92,[1,2,14,13]),
}
def check(ok,message):
    if not ok: raise ValueError(message)
def hash_of(raw): return sha256(raw).hexdigest()
def raster(src,label,digest,area,bbox):
    check(src['name']==label and src['size']==16 and len(src['rows'])==16,'Wrong pixel source')
    im=Image.new('RGBA',(16,16))
    opaque=set()
    for y,row in enumerate(src['rows']):
        check(len(row)==16,'Invalid manual row')
        for x,char in enumerate(row):
            if char!='.':
                opaque.add((x,y))
                rgb=bytes.fromhex(src['palette'][char])
                check(len(rgb)==3,'Invalid RGB source')
                im.putpixel((x,y),tuple(rgb)+(255,))
    check(len(opaque)==area and list(im.getbbox())==bbox and hash_of(im.tobytes())==digest,'Pixel witness mismatch')
    hits=set()
    pending=[next(iter(opaque))]
    while pending:
        xy=pending.pop()
        if xy in hits: continue
        hits.add(xy)
        x,y=xy
        pending.extend(q for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if q in opaque-hits)
    check(hits==opaque,'Disconnected hand art')
    stream=BytesIO()
    im.save(stream,'PNG')
    return stream.getvalue()
def descriptor(rows,stem,label,code):
    identity='origins:'+stem
    art='origins_drop:item/'+stem
    matching=[row for row in rows if row['identity']==identity]
    check(len(matching)==1,'Missing or duplicated exact drop identity')
    row=matching[0]
    carrier='minecraft:prismarine_crystals'
    check((row['origin'],row['category'],row['label'],row['carrier'],row['modelId'],
           row['reservedFallbackThreshold'],row['prospectiveArtPath'])
          ==('proposal_only','rare_signature',label,carrier,code,code+1,art),'Exact drop metadata changed')
    expected={'id':carrier,'count':1,'components':{
       'minecraft:item_name':json.dumps({'text':label},separators=(',',':')),
       'minecraft:custom_model_data':code,'minecraft:max_stack_size':64,
       'minecraft:custom_data':{'origins_drop':{'schema':1,'id':identity}},
    }}
    check(row['nativeStackCandidate']==expected,'Stack witness mismatch')
    check(not any({code,code+1}&{r['modelId'],r['reservedFallbackThreshold']} for r in rows if r is not row),'Registry selector collision')
    return identity,art
def build(base,registry,sources):
    check(hash_of(base)==BASE and hash_of(registry)==prev.REPORT,'Exact seven-item archive and registry needed')
    report=json.loads(registry)
    check(report['runtimeEnabled'] is report['artAssigned'] is False,'Scope changed')
    check(set(sources)==set(SPECS),'Unexpected art scope')
    with ZipFile(BytesIO(base)) as z:
        check(len(set(z.namelist()))==len(z.namelist()),'Duplicate base asset path')
        old={n:z.read(n) for n in z.namelist()}
    files=dict(old)
    doc=json.loads(old[prev.VANILLA])
    prior=doc['overrides']; steps={row['predicate']['custom_model_data'] for row in prior}
    additions={}; witnessed=[]
    for stem,(label,code,digest,area,bbox) in SPECS.items():
        identity,art=descriptor(report['descriptors'],stem,label,code)
        check(not {code,code+1}&(steps|additions.keys()),'Carrier selector conflict')
        additions[code]=art
        additions[code+1]=prev.FALLBACK
        tex=prev.ROOT+'textures/item/'+stem+'.png'
        model=prev.ROOT+'models/item/'+stem+'.json'
        check(tex not in files and model not in files,'Existing member would be overwritten')
        files[tex]=raster(sources[stem],label,digest,area,bbox)
        files[model]=prev.enc({'parent':'minecraft:item/generated','textures':{'layer0':art}})
        witnessed.append({'identity':identity,'label':label,'model':code,'fallback':code+1,'rawRGBA':digest,'origin':'proposal_only'})
    doc['overrides']=sorted(prior+[{'predicate':{'custom_model_data':code},'model':art} for code,art in additions.items()],
                            key=lambda item:item['predicate']['custom_model_data'])
    new_codes={w['model']:additions[w['model']] for w in witnessed}
    # Last-greater-or-equal changes only at a threshold; inspect both ends of each interval.
    checks={-2147483648,0,2147483647,430011,430041}
    for value in steps|additions.keys():
        checks.update((value-1,value,value+1))
    for code in checks:
        check(prev.selected(doc['overrides'],code)==new_codes.get(code,prev.selected(prior,code)),
              'Non-target carrier selection changed')
    files[prev.VANILLA]=prev.enc(doc)
    meta=json.loads(old['pack.mcmeta'])
    meta['pack']['description']='ORIGINS six canonical + three proposed drop visuals REVIEW only'
    files['pack.mcmeta']=prev.enc(meta)
    manifest='origins-basalt-bill-proposal.json'
    check(manifest not in files,'Unexpected existing manifest')
    files[manifest]=prev.enc({'sourceRegistry':prev.REPORT,'baseSha256':BASE,'descriptors':witnessed,
      'artApproval':False,'productionMounted':False,'nativeIssuance':False,'approvalChanges':False,
      'legacySelectorsAssigned':False,'integerThresholdSamples':len(checks)})
    check({k for k in old if old[k]!=files[k]}=={prev.VANILLA,'pack.mcmeta'},'Existing art changed')
    check(len(files)==len(old)+5,'Unexpected asset changes')
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('base','registry','out'):p.add_argument(k,type=Path)
    a=p.parse_args()
    raw=build(a.base.read_bytes(),a.registry.read_bytes(),json.loads(SOURCE.read_text()))
    with a.out.open('xb') as f:f.write(raw)
    print(hash_of(raw))
if __name__=='__main__':main()
