"""Resource pack and matching editable source for the three exact canonical issued tools."""
import argparse
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'articuno'))
try:
    import build_starter_art as still
    import build_regional_art as other
finally:
    sys.path.pop(0)

AME={
 'articuno':('stillwing_hand_axe','Stillwing Hand Axe','wooden_axe',423210,'stillwing:{tool:1b}',still),
 'zapdos':('stormkeeper_shears','Stormkeeper Shears','shears',423230,'origins_realm_harvest:{realm:2,tier:1,tool:1b}',other),
 'moltres':('ashford_pick','Ashford Pick','wooden_pickaxe',423232,'origins_realm_harvest:{realm:3,tier:1,tool:1b}',other),
}
ISSUER_PREFIX='data/origins_canonical_tool_issue/function/issue/'
FORMAT=34

def audit_issuer(path):
    with ZipFile(path) as z:
        assert z.testzip() is None
        p=json.loads(z.read('pack.mcmeta'))
        assert p['pack']['pack_format']==48
        evidence={}
        for realm,(key,name,base,cmd,marker,source) in AME.items():
            assert source.ITEMS[key]==(name,base,cmd)
            path_=ISSUER_PREFIX+realm+'.mcfunction'
            data=z.read(path_)
            destinations=set(); stack=None
            for line in data.decode('utf-8').splitlines():
                if 'run item replace entity @s' not in line:continue
                m=re.fullmatch(r'(.*)run item replace entity @s (hotbar|inventory)\.(\d+) with (.*?) 1',line)
                assert m is not None and f'unless items entity @s {m[2]}.{m[3]} *' in m[1],line
                dest=m[2],int(m[3]);assert dest not in destinations
                destinations.add(dest)
                if stack is None:stack=m[4]
                later=m[4]
                assert later==stack and later.startswith(f'minecraft:{base}[')
                assert f'custom_model_data={cmd},' in later and f'custom_data={{{marker}}}' in later
                name_component=re.search(r"custom_name='([^']*)'",later)
                assert name_component and json.loads(name_component[1])=={'text':name}
            assert destinations==({('hotbar',i) for i in range(9)}|{('inventory',i) for i in range(27)})
            evidence[realm]=dict(alias=key,name=name,carrier='minecraft:'+base,
                                 exact_CMD=cmd,holding_marker=marker,protected_inventory_targets=len(destinations),
                                 canonical_issue_file_sha256=sha256(data).hexdigest())
    return evidence

def render_assets(which,source):
    source_tex=source.atlas()
    model,bb=source.models(which,source_tex)
    embedded=b64decode(bb['textures'][0]['source'].split(',')[1])
    assert embedded==source_tex
    assert len(model['elements'])>6 and len(bb['outliner'])>=2
    assert model['display']==bb['display']
    for game,edit in zip(model['elements'],bb['elements'],strict=True):
        assert game['from']==edit['from'] and game['to']==edit['to']
        assert all(edit['faces'][face]['uv']==[round(v*4,4) for v in game['faces'][face]['uv']] for face in source.FACES)
    icon=source.png(source.sprite(which))
    img=Image.open(BytesIO(icon))
    assert img.size==(32,32) and img.mode=='RGBA' and img.getextrema()[3]==(0,255)
    return model,bb,source_tex,icon

def bind(source,key,base,cmd,under,patch):
    itemloc=f'assets/minecraft/models/item/{base}.json'
    fallback=dict(parent='minecraft:item/'+('generated' if base=='shears' else 'handheld'),
                  textures={'layer0':'minecraft:item/'+base})
    old=json.loads(under[itemloc]) if itemloc in under else fallback
    prior=list(old.get('overrides',[])); ref=source.NS+':item/'+key
    already=[r for r in prior if r['predicate'].get('custom_model_data')==cmd]
    if already:
        assert already==[{'predicate':{'custom_model_data':cmd},'model':ref}],(base,already)
        assert still.pick(old,cmd)==ref
        return itemloc,old,True
    threshold=lambda r:r['predicate'].get('custom_model_data',0)
    a=[r for r in prior if threshold(r)<cmd];b=[r for r in prior if threshold(r)>cmd]
    if a+b!=prior:raise ValueError(f'Unsupported reordered predicates for {base}')
    path=f'assets/{source.NS}/models/item/base_{base}.json'
    default={k:v for k,v in old.items() if k!='overrides'}
    patch[path]=default
    refill=source.NS+':item/base_'+base
    more=[dict(predicate={'custom_model_data':cmd},model=ref),
          dict(predicate={'custom_model_data':cmd+1},model=refill)]
    more.extend(dict(r,predicate=dict(r['predicate'],custom_model_data=cmd+1)) for r in a)
    final=dict(default,overrides=a+more+b)
    for n in (None,0,*range(421800,423256),424000,500000):
        now=still.pick(final,n)
        if n==cmd:assert now==ref
        else:
            before=still.pick(old,n)
            assert now==before or (before is None and now==refill),(base,n,now,before)
    return itemloc,final,False

def raw(v):
    return v if isinstance(v,bytes) else json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()

def build(path,issuer,underlay):
    scope=audit_issuer(issuer)
    path.mkdir(parents=True,exist_ok=True)
    base={}
    if underlay:
        with ZipFile(underlay) as u:
            base={p:u.read(p) for p in u.namelist() if not p.endswith('/')}
        assert json.loads(base['pack.mcmeta'])['pack']['pack_format']==FORMAT
    patch={}
    vanilla=set()
    source_path=path/'ORIGINS-Canonical-Starter-Blockbench.zip'
    with ZipFile(source_path,'w') as zz:
        for realm,(key,name,carrier,cmd,marker,src) in AME.items():
            m,bb,t,ico=render_assets(key,src)
            namespace=src.NS
            s=f'assets/{namespace}/'
            mpath=s+f'models/item/{key}.json'; iconloc=s+f'textures/item/{key}.png'
            if bb['name']!=name:raise ValueError('Editor model name drift')
            model_texture=m['textures']['0'].split(':')[1]
            textureloc=s+f'textures/{model_texture}.png'
            for p,v in ((mpath,m),(textureloc,t),(iconloc,ico)):
                if p in base and raw(v)!=base[p]:raise ValueError(f'Existing approved asset bytes differ: {p}')
                patch[p]=v
            loc,selector,existing=bind(src,key,carrier,cmd,base,patch)
            patch[loc]=selector;vanilla.add(loc)
            for f,p in ((key+'.bbmodel',bb),(key+'.png',ico)):
                still.stable_write(zz,realm+'/'+f,p)
            scope[realm].update(held_model=namespace+':item/'+key,texture_atlas=m['textures']['0'],source_parts=len(bb['elements']),
                editable_outliner_groups=len(bb['outliner']),exact_selector_reused=existing)
    for key,v in patch.items():
        if key in base and key not in vanilla and base[key]!=raw(v):raise ValueError(f'Unexpected underlay art collision: {key}')
    meta={'pack':{'pack_format':FORMAT,'description':'ORIGINS | Canonical starter tools'}}
    name='ORIGINS-Canonical-Starter-Combined.zip' if underlay else 'ORIGINS-Canonical-Starter-Art.zip'
    pp=path/name
    with ZipFile(pp,'w') as p:
        payload=(base if base else {'pack.mcmeta':meta})|patch
        for k,v in sorted(payload.items()):still.stable_write(p,k,v)
    with ZipFile(pp) as p,ZipFile(source_path) as z:
        assert p.testzip() is None and z.testzip() is None
        assert all(p.read(k)==v for k,v in base.items() if k not in vanilla)
        for realm,(key,_,carrier,cmd,_,src) in AME.items():
            rule=json.loads(p.read(f'assets/minecraft/models/item/{carrier}.json'))
            assert still.pick(rule,cmd)==src.NS+':item/'+key
            m=json.loads(p.read(f'assets/{src.NS}/models/item/{key}.json'))
            name_,loc=m['textures']['0'].split(':',1)
            assert f'assets/{name_}/textures/{loc}.png' in p.namelist()
            assert realm+'/'+key+'.bbmodel' in z.namelist()
    result=dict(issuer_zip_sha256=sha256(issuer.read_bytes()).hexdigest(),source_models=scope,
                build_mode='combined' if underlay else 'standalone_additive',
                resource_pack_sha256=sha256(pp.read_bytes()).hexdigest(),
                new_aliases=[],edited_datapack=False,covered_vanilla_selectors=sorted(vanilla),
                client_verified=False)
    (path/'Canonical-Starter-Art-Proof.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--issuer',required=True,type=Path)
    cli.add_argument('--underlay',type=Path)
    cli.add_argument('--out',type=Path,default=Path('build/canonical-starter-art'))
    a=cli.parse_args();build(a.out,a.issuer,a.underlay)
