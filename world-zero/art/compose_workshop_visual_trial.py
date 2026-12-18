"""One private 1.21.1 visual stack; preserve all unrelated tool/gear routing."""
from argparse import ArgumentParser
import json
from pathlib import Path
from zipfile import ZipFile

from bind_issued_workshop_materials import ITEMS,NS,model_path,pack_members,pinned,digest
from cistern_fitting_client import select,resource_path
from inventory_material_sprites import MATERIALS,safe_add,json_bytes,verify_underlays

LOWERS=('ac236accf1c650b360f6f64ebad41228db2b5628f9731d19fe33850efa497ae7',
        'c9200d46ae618ce010683e36a6f32a64aa266aa48ec9bbdde6a6267bf7bdcc88',
        'b5d3b88c971b13dd6398d4c66f026641110f6e70921743432efb7746eaad03b0')
HARVEST='5d9036350661d8307e426cce17235ffaffae3256146f891c1fe14011f44853ed'
WORKSHOP='90cc7ee306572837e7f8587c10bf2415f0805d35d35b51b8728263a2dbc7d4ff'


def read(path,sha):
    with pack_members(pinned(path,sha)) as z:
        if any(n.startswith('data/') for n in z.namelist()):
            raise ValueError('client review must not bundle datapacks')
        return {p:z.read(p) for p in z.namelist() if p.startswith('assets/') and not p.endswith('/')}


def export(lowers,harvest,workshop,out):
    if len(lowers)!=len(LOWERS):raise ValueError('exact three reviewed lower packs are required')
    base={}
    for path,sha in zip(lowers,LOWERS,strict=True):base.update(read(path,sha))
    verify_underlays(lowers)
    harvest_art=read(harvest,HARVEST)
    workshop_art=read(workshop,WORKSHOP)
    ref1={k:f'{v.namespace}:item/{k}' for k,v in MATERIALS.items()}
    ref2={k:f'{NS}:item/{k}' for k in ITEMS}
    expected_harvest={resource_path(alias,folder,ext) for alias in ref1.values()
                      for folder,ext in (('textures','.png'),('models','.json'))}
    carriers={v.carrier for v in ITEMS.values()}
    expected_workshop={resource_path(alias,folder,ext) for alias in ref2.values()
                       for folder,ext in (('textures','.png'),('models','.json'))}|{model_path(c) for c in carriers}
    resets={resource_path(f'{NS}:item/vanilla_{c}','models','.json') for c in carriers}
    if (set(harvest_art)!=expected_harvest or set(workshop_art)-resets!=expected_workshop or
        harvest_art.keys()&workshop_art.keys()):
        raise ValueError('upper layers do not address independent exact workshop identities')
    merged={**base,**harvest_art,**workshop_art}
    if any(merged[k]!=b for k,b in base.items() if k not in harvest_art and k not in workshop_art):
        raise ValueError('protected original model differs')
    checked=[]
    for refs,objects in ((ref1,MATERIALS),(ref2,ITEMS)):
        for key,alias in refs.items():
            item=objects[key];root=json.loads(merged[model_path(item.carrier)])
            model=json.loads(merged[resource_path(alias,'models','.json')])
            texture=resource_path(alias,'textures','.png')
            if (select(root,item.cmd)!=alias or any(select(root,item.cmd+d)==alias for d in (-1,1)) or
                model.get('parent')!='minecraft:item/generated' or model['textures']['layer0']!=alias
                or texture not in merged):
                raise ValueError(f'unverified exact visual route for {key}')
            checked.append(dict(item=item.name,carrier=item.carrier,cmd=item.cmd,model=alias))
    if select(json.loads(merged[model_path('copper_ingot')]),423244)!=(
            'origins_cistern_fitting:item/cistern_fitting'):
        raise ValueError('unrelated existing Cistern Fitting output changed')
    merged['pack.mcmeta']=json_bytes({'pack':{'pack_format':34,'description':'ORIGINS | Private workshop visual trial'}})
    with ZipFile(out,'x') as z:
        for key,raw in sorted(merged.items()):safe_add(z,key,raw)
    return {'schema':'origins/private-j1211-workshop-visual-trial/1','packSha256':digest(out.read_bytes()),
            'lowerStack':list(LOWERS),'drawings':[HARVEST,WORKSHOP],'sevenItemVisualRoutes':checked,
            'keptCisternFitting':True,'serverOrSaveChanged':False,'enabledByDefault':False,
            'minecraftClientRendered':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--lower',action='append',required=True,type=Path)
    for n in ('harvest','workshop','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(export(a.lower,a.harvest,a.workshop,a.output),indent=2))
