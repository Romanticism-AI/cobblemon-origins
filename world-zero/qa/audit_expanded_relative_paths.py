"""Offline block-path comparison of the stock private Rift Ring and Frostpine drill.

The sampled yaw/positions are authored examples, not exhaustive player states.
No selectors, commands, ability effects, native collision or approval is simulated.
"""
from argparse import ArgumentParser
from functools import lru_cache
from io import BytesIO
from math import dist, floor, radians, sin, cos
from pathlib import Path
from zipfile import ZipFile
import json,sys

from audit_expanded_runtime_block_contracts import BASE,RUNTIME,CANDIDATES,COOK_REVISIONS,COMMERCIAL_REVISIONS,digest,need,reader,WORLD
sys.path[:0]=[str(WORLD),str(WORLD/'combat')]
import canonical_rift_ring as ring
import canonical_drills as drills

def ring_geometry(get,origin,yaw):
    yaw=radians(yaw)
    corners=((0,0),*ring.CORNERS)
    floor_names={'minecraft:'+m for m in ring.FLOOR}
    for sample in range(17):
        x=origin[0]-sin(yaw)*sample/4
        z=origin[2]+cos(yaw)*sample/4
        for dx,dz in corners:
            for dy in (0,1,1.7):
                p=floor(x+dx),floor(origin[1]+dy),floor(z+dz)
                b=get(p)
                if b is None:return 'UNLOADED'
                if b!='minecraft:air':return 'PATH_BLOCKED'
    for dx,dz in corners:
        p=floor(x+dx),floor(origin[1]-.1),floor(z+dz)
        b=get(p)
        if b is None:return 'UNLOADED'
        if b not in floor_names:return 'LANDING_BLOCKED'
    return 'SAMPLED_CLEAR'

def drill_geometry(get):
    # Independent exact sample of the emitted 0.5-block eye trace.
    a=(drills.FAR[0]+.5,drills.FAR[1]+1.62,drills.FAR[2]+.5)
    b=(drills.TARGET[0]+.5,drills.TARGET[1]+.15,drills.TARGET[2]+.5)
    target=(drills.TARGET[0]+.5,drills.TARGET[1],drills.TARGET[2]+.5)
    length=dist(a,b)
    rows=[]
    for n in range(1,25):
        pos=tuple(u+(v-u)*n*.5/length for u,v in zip(a,b))
        p=tuple(map(floor,pos)); material=get(p)
        rows.append([p,material])
        if material not in ('minecraft:air','minecraft:cave_air'):
            return {'status':'UNLOADED' if material is None else 'BLOCKED','samples':rows}
        if dist(pos,target)<=.62:
            return {'status':'SAMPLED_CLEAR','samples':rows}
    return {'status':'OUT_OF_RANGE','samples':rows}

def audit(runtime,base,candidate,revision,catalog):
    need(digest(runtime)==RUNTIME and digest(base)==BASE,'exact runtime and baseline required')
    need(digest(candidate)==CANDIDATES[revision],'exact candidate required')
    with ZipFile(runtime) as outer:
        with ZipFile(BytesIO(outer.read('datapacks/ORIGINS-Canonical-Rift-Ring-OFF.zip'))) as z:
            expected=ring.build(catalog)
            need(len(z.namelist())==len(expected) and all(z.read(k).decode()==v for k,v in expected.items()),'Rift Ring generated source mismatch')
        with ZipFile(BytesIO(outer.read('datapacks/ORIGINS-Canonical-Drills-OFF.zip'))) as z:
            trace=z.read('data/origins_canonical_drills/function/trace.mcfunction').decode()
            need('positioned ^ ^ ^0.5' in trace and 'distance=..0.62' in trace and 'minecraft:air unless block ~ ~ ~ minecraft:cave_air' in trace,'unexpected drill trace')
    x,y,z=ring.COURT
    origins=[(x+.5+i/2,y,z+.5+j/2) for i in range(-8,9) for j in range(-8,9) if i*i+j*j<=64]
    yaw_values=range(0,360,15)
    statuses={key:0 for key in ('UNLOADED','PATH_BLOCKED','LANDING_BLOCKED','SAMPLED_CLEAR')}
    different=[];sampled_blocks={}
    with ZipFile(base) as old,ZipFile(candidate) as new:
        original,updated=reader(old),reader(new,cook_plants=revision in COOK_REVISIONS,commercial_shelf=revision in COMMERCIAL_REVISIONS,blackglass_hosts=revision in ("physical-blackglass-hosts-v1","physical-gather-hosts-v2","acreage-gathering-combined","wet-late-combined","wet-capacity-combined","wet-hunt-fans-combined","wet-sorting-arch-combined","wet-seventy-two-combined"),stormfern_hosts=revision in ("physical-gather-hosts-v2","acreage-gathering-combined","wet-late-combined","wet-capacity-combined","wet-hunt-fans-combined","wet-sorting-arch-combined","wet-seventy-two-combined"),meltwater=revision in ("wet-late-combined","wet-capacity-combined","wet-hunt-fans-combined","wet-sorting-arch-combined","wet-seventy-two-combined"))
        @lru_cache(None)
        def before(p): return original(p)
        @lru_cache(None)
        def after(p): return updated(p)
        for origin in origins:
            for yaw in yaw_values:
                a,b=ring_geometry(before,origin,yaw),ring_geometry(after,origin,yaw)
                statuses[a]+=1
                if a!=b:different.append({'origin':origin,'yaw':yaw,'before':a,'after':b})
        original_trace,updated_trace=drill_geometry(before),drill_geometry(after)
        sampled_blocks={'before':before.cache_info().currsize,'after':after.cache_info().currsize}
    need(statuses['UNLOADED']==0 and statuses['SAMPLED_CLEAR']>0,'baseline requires clear loaded examples')
    need(original_trace['status']=='SAMPLED_CLEAR','baseline drill ray no longer clear')
    return {'schema':'origins/relative-path-offline/1','candidate':CANDIDATES[revision],'runtime':RUNTIME,
            'riftRingGeometry':{'origins':len(origins),'headings':len(yaw_values),'outcomes':statuses,
                'changed':different,'sampledBlocks':sampled_blocks,'allSampledOutcomesPreserved':not different},
            'frostpineDrillAim':{'original':original_trace,'candidate':updated_trace,
                'exactSampledRayPreserved':original_trace==updated_trace},
            'runtimeMountAuthorized':False,'actualCommandExecution':False,'nativeClientObserved':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('runtime','base','candidate','catalog','out'):p.add_argument(n,type=Path)
    p.add_argument('--revision',choices=CANDIDATES,required=True)
    a=p.parse_args(); report=audit(a.runtime,a.base,a.candidate,a.revision,a.catalog)
    need(report['riftRingGeometry']['allSampledOutcomesPreserved'] and report['frostpineDrillAim']['exactSampledRayPreserved'],'relative path changes')
    with a.out.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
