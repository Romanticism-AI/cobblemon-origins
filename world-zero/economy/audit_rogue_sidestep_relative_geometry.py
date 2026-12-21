"""Conservative continuous swept-column envelope for exact private Rogue drill."""
from argparse import ArgumentParser
from fractions import Fraction as Q
from math import floor
from pathlib import Path
from zipfile import ZipFile
import json,re
import audit_current_regional_cook_geometry as a
from stormfern_usable_repair_reserve import read,need

PACK='ORIGINS-Private-Rogue-Sidestep-Talent-OFF.zip'
PIN='a7d9e634882b9a5e655f52fa568d1374c95bcff81d0a0b54c97f4e4178df5d2a'
NS='origins_private_rogue_sidestep';P=f'data/{NS}/function/'

def command_envelope(review):
    outer=read(review,a.REVIEW);files=read(outer[a.composition.c.REVIEW+PACK],PIN)
    m=json.loads(files['origins-private-rogue-sidestep.json']);center=tuple(Q(str(x)) for x in m['center']);radius=Q(str(m['start_radius']));half=Q(str(m['swept_half_width']))
    scope=files[P+'scope.mcfunction'].decode();need('nbt={OnGround:1b,DeathTime:0s}' in scope and 'x=-1175.5,y=116,z=-501.5,distance=..0.12' in scope,'exact grounded scope changed')
    need(center==(Q('-1175.5'),Q(116),Q('-501.5')) and radius==Q('.12') and half==Q('.37') and m['default_off'] is True,'scope metadata changed')
    need(files[P+'column.mcfunction'].decode().splitlines()==['execute unless loaded ~ ~ ~ run return 0', 'execute unless block ~ ~-0.1 ~ minecraft:polished_andesite run return 0','execute unless block ~ ~ ~ minecraft:air run return 0','execute unless block ~ ~1 ~ minecraft:air run return 0','execute unless block ~ ~1.8 ~ minecraft:air run return 0','return 1'],'relative column predicates changed')
    need(files[P+'body.mcfunction'].decode().splitlines()==[f'execute unless function {NS}:column run return 0',*[f'execute positioned ~{x} ~ ~{z} unless function {NS}:column run return 0' for x in ('-0.37','0.37') for z in ('-0.37','0.37')],'return 1'],'swept body geometry changed')
    for stem,end in (('path',8),('talent4/short',5)):
        for direction,sign in (('left',1),('right',-1)):
            data=files[P+stem+'/'+direction+'.mcfunction'].decode().splitlines();steps=[re.fullmatch(r'execute positioned \^(-?[0-9.]+) \^ \^ unless function '+NS+r':body run return 0',v) for v in data[:-1]]
            need(all(steps) and [Q(x.group(1)) for x in steps]==[Q(sign*i,8) for i in range(end+1)] and data[-1]=='return 1','path sample drift')
            movement_file=P+('cast/' if stem=='path' else 'talent4/move/')+direction+'.mcfunction';lines=files[movement_file].decode();need('execute rotated ~ 0 anchored feet unless function '+NS+':'+stem+'/'+direction in lines,'rotation/grounded path dispatch changed')
    maxreach=radius+Q(1)+half
    # Axis-aligned superset of any heading, any signed lateral step,
    # any permitted starting position and all world-axis body offsets.
    xs=range(floor(center[0]-maxreach),floor(center[0]+maxreach)+1);zs=range(floor(center[2]-maxreach),floor(center[2]+maxreach)+1)
    ys=range(floor(center[1]-radius-Q('.1')),floor(center[1]+radius+Q('1.8'))+1)
    points=[(x,y,z) for x in xs for y in ys for z in zs]
    need(len(points)==27,'unexpected swept voxel bound')
    return points

def audit(review,baseline,target):
    need(a.native.digest(baseline)==a.SOURCES['canonical'],'exact reviewed arrival court required');pin=a.native.digest(target);need(pin in a.TARGETS,'exact expanded V1/V2 required')
    points=command_envelope(review.read_bytes());rows=[]
    with ZipFile(baseline) as old,ZipFile(target) as new:
        before,after=a.native.reader(old),a.native.reader(new)
        for pos in points:
            x,y=before(pos),after(pos);need(x==y==('minecraft:polished_andesite' if pos[1]==115 else 'minecraft:air'),'swept column witness changed or absent');rows.append({'at':pos,'material':x})
    return {'schema':'origins/rogue-sidestep-relative-envelope/1','sourceReview':a.REVIEW,'pack':PIN,'baseline':a.SOURCES['canonical'],'target':pin,
        'boundedAllYawPredicateCells':len(points),'solidSupportCells':9,'airCells':18,'allExact':True,'groundedStartRadius':.12,'maxLateralDisplacement':1.0,
        'bodyWorldAxisOffset':.37,'envelopeCoversAllReviewedCommandSamples':True,'nativeActorAndChunkLoadVerified':False,'nativeMovementVerified':False,'runtimeActivated':False,'witnesses':rows}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('review','baseline','target','out'):p.add_argument(k,type=Path)
    r=p.parse_args();proof=audit(r.review,r.baseline,r.target)
    with r.out.open('x') as f:json.dump(proof,f,indent=2,sort_keys=True);f.write('\n')
    print(json.dumps({k:v for k,v in proof.items() if k!='witnesses'},sort_keys=True))
