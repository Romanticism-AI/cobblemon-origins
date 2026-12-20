"""Read compiler-bound resource stands and prove actual native dry voxel witnesses."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import sys,json

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/n) for n in ('','moltres','qa','continental','platform')]
from compare_scoria_landscape_routes import SCORIA_MATERIAL_REVIEW
from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import parse_chunk
import canonical_frostpine as frost
import canonical_stormfern as storm
import canonical_blackglass as black

def at(p,dy):return p[0],p[1]+dy,p[2]
def material(m):return m.removeprefix('minecraft:')
def build(root,geometry):
    if sha256(geometry.read_bytes()).hexdigest()!=SCORIA_MATERIAL_REVIEW:raise ValueError('exact material review required')
    rows=[];expected={}
    for realm,nodes,resource,profession in (
        ('articuno',frost.bind(root),'Frostpine Timber','Lumberjack'),
        ('zapdos',storm.bind(root)[0],'Stormfern Fiber','Herbalist'),
        ('moltres',black.bind(root)['nodes'],'Blackglass Copper','Miner')):
        for p in nodes:
            feet=tuple(p.get('feet',p.get('standing_feet')));host=tuple(p['host'])
            floor=material(p.get('foot_support',p.get('floor',p.get('standing_floor'))))
            if feet[1]!=host[1] or abs(feet[0]-host[0])+abs(feet[2]-host[2])!=1:raise ValueError('incorrect canonical resource stance')
            w={at(feet,-1):floor,feet:None,at(feet,1):None,at(feet,2):None}
            if realm=='articuno':
                w.update({at(host,i):'stripped_spruce_log' for i in range(p['shaft_height'])})
                w[at(host,-1)]=p['root_support']
            elif realm=='zapdos':w.update({host:None,at(host,-1):None,at(host,1):None,at(host,-2):p['soil']})
            else:w.update({host:None,at(host,1):None,at(host,-1):material(p['host_base'])})
            for q,m in w.items():
                if q in expected and expected[q]!=m:raise ValueError('inconsistent native resource witness')
                expected[q]=m
            rows.append(dict(realm=realm,name=resource+' · '+p.get('label',p['id'].replace('_',' ').title()),
                             category='resource',profession=profession,feet=feet,host=host,startsOff=True,playerTested=False))
    if len(rows)!=9 or len({p['feet'] for p in rows})!=9:raise ValueError('incorrect resource census')
    cache={};regions={}
    with ZipFile(geometry) as z:
        for (x,y,k),m in expected.items():
            cx,cz=x//16,k//16
            if (cx,cz) not in cache:
                name=f'region/r.{cx//32}.{cz//32}.mca'
                if name not in regions:regions[name]=records(z.read(name))
                p=regions[name].get(chunk_key(cx,cz))
                cache[cx,cz]=parse_chunk(payload(p),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'}) if p else {}
            val=cache[cx,cz].get((x%16,y,k%16))
            if (None if val is None else material(val))!=m:raise ValueError('native work face differs at '+str((x,y,k)))
    return {'schema':'origins/extended-atlas-resource-witness/1','geometrySha256':SCORIA_MATERIAL_REVIEW,'witnessVoxels':len(expected),'nodes':rows,'allNodesStartOff':True,'nativeGameplayVerified':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('root','geometry','out'):p.add_argument(k,type=Path)
    a=p.parse_args()
    with a.out.open('x') as f:json.dump(build(a.root,a.geometry),f,indent=2);f.write('\n')
