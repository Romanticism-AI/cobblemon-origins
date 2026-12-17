"""Fulgar Runworks L6: continental dry catwalk halls and service return, no runtime."""
import argparse
import gzip
import json
from math import sin
from pathlib import Path

import continental as geo
import freight_and_outwash as sparse
import reedglass_sluice_l3 as earlier
import thunderhead_approach as macro
from moraine_seam import cross

ROAD=macro.START
ROAD_CONTACT=(2363,113,227)
JOIN=(2364,113,227)
ANCHORS={
 'entry':(2374,113,227),'prepare':(2381,113,227),'test':(2402,115,219),
 'combine':(2417,113,227),'guardian':(2426,113,227),'return':(2425,113,238),
 'restore':(2371,113,227),
}
HALLS={
 'receiving':dict(name='Load Bay',anchor=ANCHORS['prepare']),
 'catwalks':dict(name='Conductor Court',anchor=ANCHORS['test']),
 'release':dict(name='Runworks Chamber',anchor=ANCHORS['guardian']),
}
MIDDLE=(JOIN,(2374,113,227),(2381,113,227),(2388,113,227),(2407,113,227),
        (2417,113,227),(2426,113,227))
UPPER=((2384,113,227),(2387,114,223),(2392,115,219),(2402,115,219),
       (2408,114,219),(2413,113,225),(2417,113,227))
LOWER=((2384,113,227),(2387,112,232),(2393,111,235),(2404,111,235),
       (2411,112,234),(2415,113,230),(2417,113,227))
RETURN=((2426,113,227),(2428,113,232),(2425,113,238),(2422,113,243),
        (2411,113,245),(2397,113,246),(2386,113,245),(2377,113,242),(2373,113,238),
        (2371,113,234),(2371,113,227))
RECOVERY=((2398,107,230),(2398,108,232),(2397,109,233),(2396,110,234),(2396,111,235))


def build():
    original,water,cap,*_=macro.build_terrain()
    # Exact nearby footprint awareness, including previous canonical L3 geometry.
    _,_,reed,_=earlier.build()
    prev={**original,**cap,**reed}
    occupied={(x,z) for x,y,z in prev}|{(x,z) for x,y,z in water}

    floors={}
    room_names={}
    def room(label,x0,x1,z0,z1,foot,exponent):
        cx=(x0+x1)*.5;cz=(z0+z1)*.5;rx=(x1-x0)*.5+.65;rz=(z1-z0)*.5+.65
        for z in range(z0,z1+1):
            for x in range(x0,x1+1):
                if abs((x-cx)/rx)**exponent+abs((z-cz)/rz)**exponent<=1:
                    room_names[x,z]=label;floors[x,z]=foot
    room('load_bay',2376,2386,220,234,113,4)
    room('collector_low',2386,2413,215,239,107,4)
    room('runworks',2414,2435,219,239,113,3.7)
    room('maintenance_bay',2420,2429,237,242,113,3)

    lines=(MIDDLE,UPPER,LOWER,RETURN,RECOVERY)
    catwalk_decks={}
    for name,knots in zip(('freight','north','grounded','service','recovery'),lines):
        for (x,z),h in cross(knots).items():
            for offset in (-1,0,1):
                u,v=x,z+offset
                if name=='service' or name=='freight' and x<2386:
                    floors[u,v]=h;room_names[u,v]=name
                elif name=='freight' and x>2413:
                    floors[u,v]=h;room_names[u,v]=name
                else:
                    catwalk_decks[u,v]=h,name
    for name,knots in zip(('freight','north','grounded','service','recovery'),lines):
        for (x,z),h in cross(knots).items():
            if name=='service' or (name=='freight' and not 2386<=x<=2413):
                floors[x,z]=h;room_names[x,z]=name
            else:catwalk_decks[x,z]=h,name

    if occupied&(set(floors)|set(catwalk_decks)):raise ValueError('Interior would replace existing terrain')
    shell={}
    for x,z in {*floors,*catwalk_decks}:
        for u in range(max(2364,x-4),x+5):
            for v in range(z-4,z+5):
                if (u,v) in occupied:continue
                d=abs(x-u)+abs(z-v)
                if d<=6 and ((u,v) not in shell or d<shell[u,v]):shell[u,v]=d

    blocks={}
    for (x,z),dist in shell.items():
        h=floors.get((x,z),110 if x>2386 else 111)
        tall=14 if room_names.get((x,z))=='collector_low' else 6
        roof=h+tall+int(dist<2 and sin(x*.2+z*.09)>.2)-dist//4
        if x<2374:roof=h if (x,z) in floors else h+1
        bottom=h-4 if (x,z) in floors else h-2
        for y in range(bottom,roof+1):
            if (x,z) in floors and h<=y<h+tall:continue
            if y==h-1 and (x,z) in floors:mat='tuff_bricks' if h==113 else 'basalt'
            elif y==roof:mat='basalt' if (x+z)%6 else 'tuff'
            else:mat='stone' if y<h else 'andesite'
            blocks[x,y,z]=mat

    # Stable dry catwalks suspend visibly over the lower chamber.
    for (x,z),(h,name) in catwalk_decks.items():
        for y in (h,h+1,h+2):blocks.pop((x,y,z),None)
        blocks[x,h-1,z]={'north':'polished_tuff','grounded':'stone_bricks',
             'freight':'andesite','service':'andesite','recovery':'tuff'}[name]
        if name!='recovery' and (x+2*z)%8==0 and x<2414:
            for y in range(floors.get((x,z),107),h-1):blocks[x,y,z]='basalt'

    all_routes={p for lane in lines for p in cross(lane)}
    # No signage. Thick dry housings with copper caps distinguish the collector station.
    for x,z,h in [(2374,225,113),(2374,229,113),(2380,223,113),(2380,232,113),
                  (2394,215,107),(2405,238,107),(2418,223,113),(2418,231,113),
                  (2428,220,113),(2430,232,113)]:
        if (x,z) in all_routes or (x,z) not in shell:continue
        for y in range(h,h+3):blocks[x,y,z]='basalt' if y<h+2 else 'copper_block'
    for x,z in [(2389,217),(2397,216),(2405,216),(2391,237),(2399,238),(2410,237)]:
        if (x,z) in all_routes:continue
        blocks[x,107,z]='smooth_basalt';blocks[x,108,z]='copper_block'
    for x,zr,h in [(2374,range(225,230),118),(2418,range(223,232),118)]:
        for z in zr:blocks[x,h,z]='tuff_bricks'
    if occupied&{(x,z) for x,y,z in blocks}:raise ValueError('Fulgar object would mutate earlier geometry')
    return prev,water,blocks


def verify(raw):
    prior,water,new=build();world={**prior,**new}
    if any(b=='water' for b in new.values()):raise ValueError('Fulgar must be physically dry')
    road=earlier.vox_dist(world,ROAD);chamber=earlier.vox_dist(world,ANCHORS['guardian'])
    old_water=earlier.vox_dist({**world,**water},ROAD)
    if not all(road.get(v)==old_water.get(v) and v in chamber for v in (ROAD_CONTACT,JOIN,*ANCHORS.values())):
        raise ValueError('Fulgar landmark cannot be reached from both ends')
    for track in (MIDDLE,UPPER,LOWER,RETURN,RECOVERY):
        bad=[(x,y,z) for (x,z),y in cross(track).items() if (x,y,z) not in road or (x,y,z) not in chamber]
        if bad:raise ValueError(('Catwalk not continuous',bad[:12]))
    closure=dict(world)
    for z in range(226,229):
        for y in range(113,117):
            closure[2396,y,z]='stone'
    blocked=earlier.vox_dist(closure,ANCHORS['prepare'])
    if (2396,113,227) in blocked or not all(k in blocked for k in [(2402,115,219),(2404,111,235),ANCHORS['combine']]):
        raise ValueError('Alternate catwalk routes insufficient under central closure')
    escape=dict(world)
    for z in range(224,231):
        for y in range(113,117):escape[2418,y,z]='stone'
    back=earlier.vox_dist(escape,ANCHORS['guardian'])
    if ROAD not in back or not all((x,y,z) in back for (x,z),y in cross(RETURN).items()):
        raise ValueError('Independent service return fails with gate shut')
    owner,_=geo.ownership(json.loads(geo.PLAN.read_text()))
    if not all(geo.realm_at(owner,x,z)=='zapdos' for x,y,z in new):
        raise ValueError('Fulgar exits Zapdos allocation')
    job=sparse.job_for('zapdos','fulgar_l6',new,raw)
    return job,dict(schema='origins.world-zero.canonical-dungeon-terrain.v1',
        name='Fulgar Runworks',realm='zapdos',level=6,status='authored_dry_interior_no_runtime_no_install',
        exterior_approach=ROAD,old_road_contact=ROAD_CONTACT,first_new_foot=JOIN,
        anchors=ANCHORS,rooms=HALLS,entrance_faces='east',gate_planes=dict(receiving=[2374,113,227],encounter=[2418,113,227]),
        physical_steps_road_to_entry=road[ANCHORS['entry']],physical_steps_road_to_guardian=road[ANCHORS['guardian']],
        dry_return_steps_with_gate_blocked=back[ROAD],catwalks=dict(freight=MIDDLE,high_ledge=UPPER,grounded=LOWER),
        both_alternatives_verified_with_closed_freight=True,dry_pit_recovery=RECOVERY,
        old_dry_voxels_preserved=len(prior),old_preview_water_voxels_preserved=len(water),
        new_dry_voxels=len(new),selected_chunks=len(job['chunks']))


def main():
    c=argparse.ArgumentParser(description=__doc__);c.add_argument('--mask',required=True,type=Path);c.add_argument('--out',required=True,type=Path)
    a=c.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    j,p=verify(raw);a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'Fulgar-Runworks-L6-Sparse-Job.json').write_text(json.dumps(j,separators=(',',':'))+'\n')
    (a.out/'Fulgar-Runworks-L6-Proof.json').write_text(json.dumps(p,indent=2)+'\n')
    print({k:v for k,v in p.items() if k not in ('catwalks','dry_pit_recovery')})


if __name__=='__main__':main()
