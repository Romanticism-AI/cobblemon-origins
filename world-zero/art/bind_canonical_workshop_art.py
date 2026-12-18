"""Build one optional 1.21.1 resource pack from exact witnessed sources; no installer."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from io import BytesIO
import json,re
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw

PINS={
'base':'6d0de5f4d0b6086f5d962797baedceb96e0dd4c0ca2db4becf538b45e730c34c',
'starter_art':'4b511d2cfb3b808104f0fd23b638665f4af196f791ac6d20dd00f9f2153aab66',
'field_art':'712bb7dbe01893a68c5b79676a6cdec940460feed031d51ebc6d68b403960b9f',
'review':'1f587e2a5668bab11eeceb93118c971339623508467ca055723fcb3d13cdb32a',
'timber16':'37f7571923aadfe9eed3499527c4d91eb0ee632dba5f728585b8089f0e53338f',
'issuer':'795be15eb27267a04643477bc9e2ec7cc8a58947a6b1ab7de711dad9311d25d3',
'frostpine':'0073250a10e432b9685d7ec146feeab5cfedab50c936fe87cf0bc01e6293b828',
'training':'ae8042b17205b95e7001b251f9e45b2bf81c9035e73d946f12ea9ca274f8c832',
'cook':'46d063a3f889951b1a2a01eef34773ba441fc2ab37a7525b1baaa12d81c24b18',
}
STOCK='30c73b1c5da787909b2f73340419fdf13b9def88'
TOOLS={
'articuno':('Stillwing Hand Axe','wooden_axe',423210,'origins_stillwing:item/stillwing_hand_axe','stillwing:{tool:1b}'),
'zapdos':('Stormkeeper Shears','shears',423230,'origins_regional:item/stormkeeper_shears','origins_realm_harvest:{realm:2,tier:1,tool:1b}'),
'moltres':('Ashford Pick','wooden_pickaxe',423232,'origins_regional:item/ashford_pick','origins_realm_harvest:{realm:3,tier:1,tool:1b}')}
NS='origins_moraine_art'
MORAINE=('Moraine Training Pick','stone_pickaxe',423215,'origins_frostpine:item/moraine_pick','origins_forge_training:{supervised:1b}')
CAKE=('Meltwater Trail Cake','bread',423245,NS+':item/meltwater_cake','origins_craft:{key:"meltwater_cake",quality:1}')
TIMBER=('Frostpine Timber','stick',423211,'origins_stillwing:item/frostpine_timber','stillwing:{timber:1b,quality:')
def demand(v,msg):
    if not v:raise ValueError(msg)
def d(b):return sha256(b).hexdigest()
def pack(path,pin):
    b=path.read_bytes()
    demand(d(b)==pin,'Unreviewed exact file: '+path.name)
    with ZipFile(BytesIO(b)) as z:
        demand(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),'Corrupt/duplicate ZIP')
        demand(all(not n.startswith('/') and '..' not in n.split('/') for n in z.namelist()),'Unsafe archive member')
        return {k:z.read(k) for k in z.namelist() if not k.endswith('/')}
def jsonraw(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def path(ref,fold,suffix):
    a,b=ref.split(':',1);return f'assets/{a}/{fold}/{b}{suffix}'
def carrier(base):return path('minecraft:item/'+base,'models','.json')
def model(ref):return path(ref,'models','.json')
def tex(ref):return path(ref,'textures','.png')
def inspect(root):
    overrides=root.get('overrides',[])
    nums=[]
    for o in overrides:
        p=o['predicate'];n=p.get('custom_model_data')
        demand(set(p)=={'custom_model_data'} and type(n) is int and n>=0,'Unsupported non-exact 1.21.1 selector')
        nums.append(n)
    demand(nums==sorted(set(nums)),'Duplicate/reordered predicates')
    return nums
def select(root,n):
    if n is None:return None
    found=None
    for o in root.get('overrides',[]):
        if n>=o['predicate']['custom_model_data']:found=o['model']
    return found
def independent_points(*roots):
    thresholds={n for root in roots for n in inspect(root)}
    return [None,*sorted({0,1,500000,*[n+d for n in thresholds for d in (-1,0,1)]})]
def check_png(raw,size=None):
    with Image.open(BytesIO(raw)) as im:
        demand(im.format=='PNG' and (size is None or im.size==(size,size)),'Unexpected PNG source size')
        if size is not None:demand(im.mode=='RGBA' and im.getchannel('A').getextrema()==(0,255),'Expected binary cutout')
        return im.copy()
def issue(w,p,rec,expect_count):
    label,base,cmd,ref,mark=rec
    raw=w[p]
    lines=[l for l in raw.decode().splitlines() if 'run item replace entity @s ' in l and f'custom_model_data={cmd},' in l]
    demand(len(lines)==expect_count and all(f'minecraft:{base}[' in l and mark in l and label in l for l in lines),
           'Issuer stack drift: '+p)
    return {'file':p,'functionSHA256':d(raw),'witnessCount':len(lines)}
def png_solid(raw):
    with Image.open(BytesIO(raw)) as i:return i.convert('RGBA')
def refs(data,ref):
    m=json.loads(data[model(ref)])
    return m,{tex(r) for r in m['textures'].values() if not r.startswith('#')}

def build(inputs):
    packs={k:pack(inputs[k],h) for k,h in PINS.items() if k!='timber16'}
    wood=inputs['timber16'].read_bytes();demand(d(wood)==PINS['timber16'],'Wrong Frostpine art witness');check_png(wood,16)
    stock=inputs['stock'].read_bytes();demand(sha1(stock).hexdigest()==STOCK,'Wrong official Java 1.21.1 art bytes')
    with ZipFile(BytesIO(stock)) as z:
        stockmodels={carrier(k):z.read(carrier(k)) for k in ('bread','stone_pickaxe')}
        slot=z.read('assets/minecraft/textures/gui/sprites/container/slot.png')
        stock_bread=z.read('assets/minecraft/textures/item/bread.png')
    base=packs['base']; field=packs['field_art'];starter=packs['starter_art'];review=packs['review']
    vm=[base,field,starter]
    demand(all(json.loads(z['pack.mcmeta'])['pack']['pack_format']==34 and not any(k.startswith('data/') for k in z) for z in vm),
           'Invalid client-only underlay')
    demand(all(json.loads(packs[k]['pack.mcmeta'])['pack']['pack_format']==48 for k in ('issuer','frostpine','training','cook')),'Not the pinned 1.21.1 issuer files')
    record=[]
    patch={}
    def prove(data,rec,real_before=None,flat=False,producers=()):
        label,b,c,alias,_=rec;loc=carrier(b)
        baseline=json.loads(data[loc]);inspect(baseline)
        demand(select(baseline,c)==alias and all(select(baseline,c+i)!=alias for i in (-1,1)),f'Leaky selector for {label}')
        variants=[]
        for n in independent_points(baseline,*([] if real_before is None else [real_before])):
            current=select(baseline,n)
            if real_before is not None and n!=c:
                before=select(real_before,n)
                if current!=before:
                    demand(before is None and json.loads(data[model(current)])==real_before,'Unexpected displaced vanilla state')
            variants.append({'cmd':n,'model':current or 'stock-root'})
        m,paths=refs(data,alias)
        if flat:demand(m.get('parent')=='minecraft:item/generated' and len(paths)==1,'Unexpected flat art route')
        else:demand(len(m.get('elements',()))>6,'Canonical tool lost geometry')
        demand(all(k in data for k in paths),'Missing exact routed visual')
        for k in paths:check_png(data[k],16 if flat else None)
        record.append({'name':label,'carrier':'minecraft:'+b,'cmd':c,'model':alias,
          'display':'flat generated 16px' if flat else 'unchanged canonical 3D display',
          'producers':list(producers),'classifierWitnesses':variants,'texturesSHA256':{k:d(data[k]) for k in paths}})
    for realm,rec in TOOLS.items():
        label,b,c,alias,_=rec
        actual=issue(packs['issuer'],f'data/origins_canonical_tool_issue/function/issue/{realm}.mcfunction',rec,36)
        m,t=refs(starter,alias)
        # These assets were already previewed; preserve exact geometry, atlas, selectors and fallback.
        keys={carrier(b),model(alias),*t}
        demand(all(k in base and base[k]==starter[k] for k in keys),f'Starter stack drift for {label}')
        prove(base,rec,producers=(actual,))
    # Moraine approved existing visualization for Tier II and supervised training, neither status changed.
    _,b,cmd,alias,_=MORAINE
    demand(carrier(b) not in base,'Stone pickaxe already has an owner in base')
    rule=json.loads(field[carrier(b)]);inspect(rule)
    fallback=select(rule,cmd+1)
    m,ts=refs(field,alias); keys={carrier(b),model(alias),model(fallback),*ts}
    demand(not keys&base.keys(),'Moraine would overwrite existing visual files')
    patch.update({k:field[k] for k in keys})
    actual=issue(packs['training'],'data/origins_private_forge_training/function/request.mcfunction',MORAINE,36)
    prove(base|patch,MORAINE,json.loads(stockmodels[carrier(b)]),producers=(actual,))
    # Frostpine covers real existing Q1-Q3; replace only the dispatched flat texture.
    frost_witness=[]
    for q in (1,2,3):
        row=(*TIMBER[:4],TIMBER[4]+str(q)+'}')
        frost_witness.append(issue(packs['frostpine'],f'data/origins_canonical_frostpine/function/deliver/{q}.mcfunction',row,36))
    old=base[tex(TIMBER[3])]
    check_png(old,32);patch[tex(TIMBER[3])]=wood
    prove(base|patch,TIMBER,flat=True,producers=frost_witness)
    # Cake's definition was already issued by the pinned OFF Cook pack. Compose only
    # the authoritative flat appearance, borrowing no server component or recipe.
    label,b,cmd,alias,_=CAKE
    stockroot=json.loads(stockmodels[carrier(b)]);demand(not inspect(stockroot),'Unexpected stock bread override')
    demand(carrier(b) not in base,'Bread already has an owner in base')
    caked=review['Sprites/meltwater_cake/16px.png'];check_png(caked,16)
    fallback=NS+':item/stock_bread'
    breadroot=dict(stockroot,overrides=[{'predicate':{'custom_model_data':cmd},'model':alias},
                                       {'predicate':{'custom_model_data':cmd+1},'model':fallback}])
    bread={carrier(b):jsonraw(breadroot),model(fallback):stockmodels[carrier(b)],
           model(alias):jsonraw({'parent':'minecraft:item/generated','textures':{'layer0':alias}}),tex(alias):caked}
    demand(not bread.keys()&(base.keys()|patch.keys()),'Bread namespace/selector collision')
    patch.update(bread)
    actual=issue(packs['cook'],'data/origins_private_shore_pith/function/cook/place/1.mcfunction',CAKE,1)
    prove(base|patch,CAKE,stockroot,flat=True,producers=(actual,))
    merged=base|patch
    demand({k for k in base if base[k]!=merged[k]}=={tex(TIMBER[3])},'A protected file changed')
    demand(not any(k.startswith('data/') for k in merged),'Unexpected server content')
    for k in (carrier('paper'),carrier('iron_ingot'),carrier('copper_ingot')):
        demand(merged[k]==base[k],'Unrelated issuer selector changed')
    proof={'schema':'origins/optional-canonical-workshop-art/1','sourcesSHA256':PINS,'officialStockSHA1':STOCK,
           'privatePackNotMounted':True,'clientRendered':False,'defaultChanged':False,'gameplayChanged':False,
           'baseProtectedMembers':len(base)-1,'onlyExistingMemberReplaced':tex(TIMBER[3]),
           'newMembers':sorted(set(merged)-set(base)),'visualRoutes':record}
    return merged,proof,(slot,old,wood,stock_bread,caked)

def archive(merged):
    b=BytesIO()
    with ZipFile(b,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(merged.items()):
            zi=ZipInfo(k,(1980,1,1,0,0,0));zi.compress_type=ZIP_DEFLATED;z.writestr(zi,v)
    return b.getvalue()

def plate(ims,out):
    slot,old,wood,vanilla,cake=map(png_solid,ims)
    p=Image.new('RGB',(710,239),'#24313e');pen=ImageDraw.Draw(p)
    pen.text((13,10),'ORIGINS | Routed flat art: Timber and Trail Cake',fill='#f1e4c6')
    for i,(title,im) in enumerate((('Timber before',old),('Timber after',wood),('Vanilla bread fallback',vanilla),('Trail Cake 423245',cake))):
        if im.width!=16:im=im.resize((16,16),Image.Resampling.NEAREST)
        x=10+i*176;pen.text((x+3,46),title,fill='#d3dfdf')
        tile=slot.copy();tile.alpha_composite(im,(1,1));p.paste(tile,(x+47,72));p.paste(tile.resize((108,108),Image.Resampling.NEAREST),(x+4,94))
    pen.text((13,219),'Exact stock inventory slot. Offline code-selected render; nothing mounted or tested in-client.',fill='#b4c6c7')
    p.save(out)
if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    for k in (*PINS,'stock','out'):ap.add_argument('--'+k.replace('_','-'),type=Path,required=True)
    a=vars(ap.parse_args());out=a.pop('out')
    merged,proof,visual=build(a);raw=archive(merged);demand(raw==archive(merged),'Non-deterministic pack')
    out.mkdir();(out/'ORIGINS-Optional-Canonical-Workshop-Art-Java-1.21.1.zip').write_bytes(raw)
    (out/'Canonical-Workshop-Art-Proof.json').write_bytes(jsonraw(dict(proof,packSHA256=d(raw)))+b'\n')
    plate(visual,out/'Routed-Art-Offline-Plate.png')
