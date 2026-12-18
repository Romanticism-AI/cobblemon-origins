"""Separate OFF-only late Zapdos beds, bound to native-decoded Gustbreak terrain."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from rushwater_private_pilot import render
from wildlife_bridge import export
from audit_counterpart_habitats import chunk_payload

WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/'platform'),str(WORLD/'continental')]
from galespine_lee_spall import parse_chunk

REGION='region/r.4.-2.mca'
GUST='60f38273fcc9d7d8a76c3ae754f650634a8063b69fc21ca2b768488bc378d7d1'
OLD='c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
NATIVE='7b8c0e5a19a17929f087ffee0e38fb4bf10ac44a06a2ddd0fcb4367d0b3963f9'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
SITES={
 'moss-lee': dict(ns='origins_gustbreak_lee',prefix='owgl',label='Gustbreak Moss Lee',root='Rattata',family='F006',
                  bed=(2287,136,-831),stand=(2281,136,-831),exit=(2272,136,-831),material='moss_block',
                  level=7, profile_min=6),
 'basalt-shoulder': dict(ns='origins_gustbreak_ridge',prefix='owgr',label='Gustbreak Basalt Shoulder',root='Geodude',
                        family='F001',bed=(2349,167,-836),stand=(2343,169,-836),exit=(2336,169,-836),
                        material='basalt',level=8, profile_min=6),
}
TERRAIN={'moss_block','andesite','tuff','basalt','smooth_basalt','polished_andesite','calcite'}


def pin(data,expected):
    if sha256(data).hexdigest()!=expected:raise ValueError('Reviewed Gustbreak input digest mismatch')


def read_region(raw,region_x=4,region_z=-2):
    blocks={}
    for x in range(region_x*32,(region_x+1)*32):
        for z in range(region_z*32,(region_z+1)*32):
            i=4*((x%32)+32*(z%32))
            if raw[i:i+3]==b'\0\0\0':continue
            for (u,y,v),m in parse_chunk(chunk_payload(raw,x,z),x,z,extra_dry={'moss_block'},
                                        persistent_spruce=True).items():
                blocks[16*x+u,y,16*z+v]=m.removeprefix('minecraft:')
    return blocks


def measure(blocks,old,proof,site):
    old_columns={(x,z) for x,_,z in old}
    if any(blocks.get(p)!=m for p,m in old.items()):
        raise ValueError('Reviewed old route packet changed')
    trail={tuple(p) for row in proof['routePoints'] for p in row}
    track={(x,z) for x,_,z in trail}
    minerals={(x,z) for (x,_,z),material in blocks.items()
              if material=='copper_block' or material.endswith('_ore')}
    forbidden=old_columns|track|minerals
    def dry(p):
        x,y,z=p
        floor=blocks.get((x,y-1,z))
        if floor not in TERRAIN or any((x,y+d,z) in blocks for d in range(3)):
            raise ValueError(f'No dry safe footing at {p}')
        return floor
    x,y,z=site['bed']
    if dry((x,y,z))!=site['material']:
        raise ValueError('Habitat material changed')
    stand=site['stand']; stop=site['exit']
    bed=[(a,y,c) for a in range(x-1,x+2) for c in range(z-1,z+2)]
    pins=[(*p,dry(p)) for p in [stand,*bed]]
    # Exact surveyed dry cross-contour routes. Restrict to one straight X transect;
    # terrain supplies altitude; do not interpolate floors or teleport.
    course=[]
    for x_ in range(x,stop[0]-1,-1):
        p=next(((x_,alt,z) for alt in range(max(100,y-3),y+4)
                if blocks.get((x_,alt-1,z)) in TERRAIN and
                not any((x_,alt+d,z) in blocks for d in range(3))),None)
        if p is None:raise ValueError('No dry reversible egress')
        if course and abs(course[-1][1]-p[1])>1:raise ValueError('Egress crosses a drop')
        course.append(p)
    if not(course[0]==site['bed'] and course[-1]==stop and stand in course and stop in trail):
        raise ValueError('Missing exact retreat interface or observation standing cell')
    if any((a,c) in forbidden for a,b,c in course[:-1]):
        raise ValueError('Egress encounters old travel or resource columns')
    margin=min(max(abs(a-u),abs(c-v)) for a,b,c in bed for u,v in forbidden)
    stand_margin=min(max(abs(stand[0]-u),abs(stand[2]-v)) for u,v in forbidden)
    if margin<5 or stand_margin<3 or sum((a-b)**2 for a,b in zip(stand,site['bed'],strict=True))<=16:
        raise ValueError(f'Work/old route or visitor/spawn exclusion zone overlap: {margin}')
    return dict(pins=pins,retreat=course,retreat_steps=len(course)-1,
                min_horizontal_margin=margin, observation_horizontal_margin=stand_margin,archive_digest=NATIVE,default_off=True,
                physical_spawn_tested=False,encounter_approved=False)


def verify(gust,old,catalog,site):
    pin(gust.read_bytes(),GUST);pin(old.read_bytes(),OLD)
    cat=catalog.read_bytes();pin(cat,CAT)
    row=next((r for r in json.loads(cat)['registry'] if r['id']==site['family']),None)
    if not row or row['species']!=site['root'] or 'Zapdos' not in row['realms'] or row['approval']!='user_approved':
        raise ValueError('Wrong Stage I realm root')
    with ZipFile(gust) as z,ZipFile(old) as o:
        raw=z.read(REGION);pin(raw,NATIVE)
        proof=json.loads(z.read('Gustbreak-Moor-Proof.json'))
        if not proof['noFluidOrResourceMarkers'] or proof['dryTrailSteps']!=[34,15,456,358]:
            raise ValueError('Unexpected Gustbreak trail and resource proof')
        data=measure(read_region(raw),read_region(o.read(REGION)),proof,site)
    return dict(data,root=site['root'],family=site['family'],level=site['level'],registry_sha256=CAT)


def build(proof,site,stock=False):
    files=render(proof,stand=site['stand'],bed=site['bed'],species=site['root'].lower(),
                 namespace=site['ns'],prefix=site['prefix'],name=site['label'],realm=2,
                 stock=stock,level=site['level'],extra_floor={'moss_block','smooth_basalt','polished_andesite','calcite'})
    key=f"data/{site['ns']}/function/eligible.mcfunction"
    files[key]=f"execute unless score @s owzp_lv matches {site['profile_min']}..10 run return 0\n"+files[key]
    return files


def main():
    p=ArgumentParser(description=__doc__)
    for k in ('gust','old','catalog','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--site',choices=SITES,required=True)
    p.add_argument('--parser-fixture',type=Path)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    if a.out.exists() or (a.parser_fixture and (a.parser_fixture==a.out or a.parser_fixture.exists()
                            or not a.parser_fixture.name.endswith('DO-NOT-INSTALL.zip'))):
        p.error('Expected new separate private outputs')
    site=SITES[a.site]; proof=verify(a.gust,a.old,a.catalog,site)
    export(build(proof,site),a.out)
    if a.parser_fixture:export(build(proof,site,stock=True),a.parser_fixture)


if __name__=='__main__':main()
