"""Export an optional, strictly additive Ember Scrape habitat bench, not a save."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

WORLD = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(WORLD / name) for name in ('', 'platform', 'continental', 'wildlife', 'qa')]
from ashford_ember_scrape import open_pad, navigate, distance2
from canonical_field_signs import PADS, retreat_route, FLOOR
from galespine_lee_spall import records, payload, chunk_key, write_region
from moltres.ember_scrape_wayfinding import HUNT_SHA, PROOF_SHA, has_view
from offline_anvil import parse_chunk, chunk_nbt, zip_item, SECTOR
from verify_anvil_with_minecraft import audit

HOSTED = '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
REGION = 'region/r.-2.1.mca'
TARGET = (-63, 39)
SITE = (-1000, 91, 629)
# An L-shaped deposit fills the cut along the original blackstone shoulder:
# dark soot at the rock contact, basalt in the seam, tuff at its dust toe.
PIECES = {
    (-1001, 90, 628): 'blackstone',
    (-1001, 90, 629): 'basalt',
    (-1001, 90, 630): 'tuff',
    (-1000, 90, 630): 'basalt',
}
LANES = ('east_outbound', 'west_outbound', 'shelter_spur')
VIEWS = {
    'east_outbound': ((-985,95,609), (-983,92,610)),
    'west_outbound': ((-1037,95,611),),
}


def need(value, message):
    if not value:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def pin(path, expected):
    raw=path.read_bytes()
    need(digest(raw)==expected, 'Unreviewed exact Ember Scrape input: '+path.name)
    return raw


def plan(archive, job, proof):
    pin(archive, HOSTED)
    authored, signed = json.loads(pin(job, HUNT_SHA)), json.loads(pin(proof, PROOF_SHA))
    need(signed['realm'] == 'moltres' and signed['spawn_state'] == 'not_wired',
         'need the exact dormant Moltres starter habitat')
    owned = {(16*c['cx']+x, y, 16*c['cz']+z): material
             for c in authored['chunks'] if c['realm']=='moltres'
             for x,z,lo,hi,material in c['columns'] for y in range(lo,hi+1)}
    with ZipFile(archive) as z:
        native = z.read('ORIGINS-Private-Rehearsal/'+REGION)
        table = {}
        for rx in (-3, -2):
            key = f'ORIGINS-Private-Rehearsal/region/r.{rx}.1.mca'
            table[rx] = records(z.read(key))
    # Reviewed local window spans both original road joins and authored marker
    # silhouettes. Changed output only ever contains the one target region.
    before = {}
    for cx in range(-65,-60):
        for cz in range(36,41):
            packet = table[cx//32].get(chunk_key(cx,cz))
            if packet:
                for (x,y,z), material in parse_chunk(payload(packet),cx,cz).items():
                    before[16*cx+x,y,16*cz+z] = material.removeprefix('minecraft:')
    field, ledge = map(tuple,(signed['field'],signed['quiet_ledge']))
    stances = PADS[2]
    protected = set(stances) | {field,ledge}
    protected.update(tuple(point) for lane in LANES for point in signed[lane])
    original_routes = {stance: retreat_route(before,stance,ledge) for stance in stances}
    protected.update(p for route in original_routes.values() for p in route['cells'])
    for x,y,z in PIECES:
        need((x//16,z//16)==TARGET and before.get((x,y-1,z))==owned.get((x,y-1,z))=='blackstone'
             and (x,y,z) not in before and (x,y,z) not in owned,
             'bench must add rock onto exact dry original blackstone and replace nothing')
        need(all((x-a)**2+(z-b)**2>4 for a,_,b in protected),
             'bench entered the two-block route or stance buffer')
    after = {**before, **PIECES}
    x,y,z = SITE
    area = {(a,y,b) for a in range(x-1,x+2) for b in range(z-1,z+2)}
    need(len(area)==9 and all((a,b+1,c) in area for a,b,c in PIECES), 'invalid footprint')
    for a,_,b in area:
        need(all((a-u)**2+(b-v)**2>16 for u,_,v in stances), 'footprint too near an observation stand')
        need(before.get((a,y-1,b))==owned.get((a,y-1,b)), 'another terrain owner on the reviewed bench')
        need(after.get((a,y-1,b)) in FLOOR, 'unapproved footing material')
    open_pad(after,SITE)
    try:
        open_pad(before,SITE)
    except ValueError:
        pass
    else:
        raise ValueError('the source already has a flat bench; do not patch it')
    for a,b,c in protected:
        need(before.get((a,b-1,c)) is not None and all((a,b+h,c) not in before for h in (0,1)),
             'an original authored witness is not standable in the reviewed baseline')
        need(all(before.get((a,b+h,c))==after.get((a,b+h,c)) for h in (-1,0,1,2)),
             'changed protected support or clearance')
    need(all(retreat_route(after,p,ledge)==v for p,v in original_routes.items()),
         'Field Signs exact dry route or checkpoints changed')
    sightings = {}
    for lane, lamps in VIEWS.items():
        for lamp in lamps:
            need(before.get(lamp)=='sea_lantern','lost native road marker')
            stands = [p for p in map(tuple,signed[lane])
                      if (p[0]-lamp[0])**2+(p[2]-lamp[2])**2<=24**2 and has_view(before,{},p,lamp)]
            need(len(stands)>=3 and all(has_view(before,PIECES,p,lamp) for p in stands),
                 'native original sightlines altered')
            sightings[str(lamp)] = len(stands)
    trails={}
    for route, other, join in zip(LANES[:2], reversed(LANES[:2]), signed['retreat_check']['source_join_feet']):
        join=tuple(join)
        blocked={(a+u,c+v) for a,b,c in signed[other]
                 if 50<distance2((a,b,c),field)<230 for u in (-1,0,1) for v in (-1,0,1)}
        existing = navigate(before,field,join,blocked)
        need(len(existing)==len(navigate(after,field,join,blocked)),
             'old exclusive lane distance changed')
        out,back=navigate(after,SITE,join,blocked),navigate(after,join,SITE,blocked)
        need(len(out)==len(back), 'bench route not reciprocal')
        trails[route]={'outbound':out,'return':back,'other_lane_blocked':True}

    packets=table[-2]
    cx,cz=TARGET
    index=chunk_key(cx,cz)
    raw=payload(packets[index])
    old=parse_chunk(raw,cx,cz)
    need(chunk_nbt(cx,cz,old)==raw, 'noncanonical target metadata is not preserved by writer')
    new={**old, **{(x%16,y,z%16):'minecraft:'+m for (x,y,z),m in PIECES.items()}}
    changed=write_region(native,packets,index,chunk_nbt(cx,cz,new))
    reread=records(changed)
    need(packets.keys()==reread.keys() and native[SECTOR:SECTOR*2]==changed[SECTOR:SECTOR*2]
         and [i for i in packets if packets[i]!=reread[i]]==[index], 'non-target chunk or timestamps changed')
    verified=parse_chunk(payload(reread[index]),cx,cz)
    need(new==verified and all(verified[q]==v for q,v in old.items())
         and len(verified)-len(old)==len(PIECES), 'native roundtrip changed more than authored new rock')
    geometry={'schema':'origins.world-zero.offline-anvil-receipt.v1',
              'regions':{REGION:{'sha256':digest(changed),'chunks':len(packets),
                                 'dry_blocks':sum(len(parse_chunk(payload(p),-64+i%32,32+i//32))
                                                  for i,p in reread.items())}},
              'terrain_chunks':len(packets)}
    geometry['dry_blocks']=geometry['regions'][REGION]['dry_blocks']
    report={'schema':'origins/private-ember-scrape-shale-bench/1','hosted_sha256':HOSTED,
            'source_region_sha256':digest(native),'candidate_region_sha256':digest(changed),
            'changed_chunk':TARGET, 'other_chunk_packets_unchanged':len(packets)-1,
            'added':[(*p,m) for p,m in sorted(PIECES.items())], 'removed_or_replaced':0,
            'foot_center':SITE, 'footprint_cells':sorted(area), 'column_clearance':3,
            'minimum_horizontal_distance_sq_from_signs':min((a-u)**2+(b-v)**2
                          for a,_,b in area for u,_,v in stances),
            'original_road_marker_views':sightings,'protected_standable_witnesses':len(protected),
            'original_sign_retreat_steps':[r['steps'] for r in original_routes.values()],
            'independent_dry_retreats':trails,
            'map_only':True,'spawns_or_ai_enabled':False,'server_started':False,
            'authenticated_client_tested':False,'default_world_modified':False}
    return changed,geometry,report


def publish(archive,job,proof,output,jar,java):
    java = str(Path(java).resolve()) if '/' in java else java
    need(not output.exists() and not output.is_symlink(), 'choose a new output directory')
    raw,geom,report=plan(archive,job,proof)
    dump=lambda value:(json.dumps(value,indent=2,sort_keys=True)+'\n').encode()
    with TemporaryDirectory(dir=output.parent) as temp:
        candidate=Path(temp)/'Ashford-Shale-Bench-Geometry.zip'
        with ZipFile(candidate,'x') as z:
            zip_item(z,REGION,raw)
            zip_item(z,'geometry-receipt.json',dump(geom))
            zip_item(z,'README.txt',b'Private terrain-only review, not a world; no runtime or install.\n')
        audit(candidate,java,jar)
        report['native_mojang_anvil_decoded']=True
        output.mkdir(exist_ok=False)
        (output/candidate.name).write_bytes(candidate.read_bytes())
        (output/'Ashford-Shale-Bench-Proof.json').write_bytes(dump(report))
    return report


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('archive','job','proof','output','server-jar'):
        p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    publish(a.archive,a.job,a.proof,a.output,a.server_jar,a.java)
