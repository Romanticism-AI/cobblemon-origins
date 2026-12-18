"""An additive dry-stone windbreak that marks Whiteout Roost's existing descent."""
import argparse
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from zipfile import ZipFile

from frostpine_deadice_fan import write_packets
from build_exploration_save import zip_item
from galespine_lee_spall import first_hit, walk, records, payload
from offline_anvil import SECTOR, parse_chunk

SOURCE = '1a817bbf0ca946ff3914dda89e1f6fae1ac0cd2b80fbe380d4f8d67716065d6b'
OLD_REGION = '32001860b905d79e110b65f1815aa159920bb0128759546e129b70a3544307d5'
APPROACH = '73e4a8d24a5c9fa36dc436452ab17731da74223123eb77191b88c009d485b764'
L10 = '53af2cf00e3904aa8d2d4823ebd813305c16ea498c060587ac611c6cd741062c'
REGION = 'region/r.-2.-5.mca'
WORLD = 'ORIGINS-Private-Rehearsal'
RIDGE = (-694,166,-2330)
OLD_SEAM = (-683,155,-2329)
LINTEL = (-673,155,-2329)
COURT = (-663,155,-2329)
# A single lapped dry-stone shoulder with an exposed broken frost seam.
# It reads as retained material at the top of an existing cut, not a signpost.
BLOCKS = {
    (-702,165,-2330): 'polished_tuff',
    (-702,164,-2329): 'tuff',
    (-701,164,-2329): 'polished_tuff',
    (-700,165,-2329): 'polished_tuff',
    (-699,165,-2329): 'tuff',
    (-700,164,-2328): 'calcite',
    (-699,164,-2328): 'polished_tuff',
    (-698,165,-2328): 'tuff',
}
VIEWS = {
    'upper ridge on arrival': ((-708,166,-2336),(-702,165,-2330)),
    'step off the high ridge': (RIDGE,(-698,165,-2328)),
    'lower return shelf': ((-701,156,-2325),(-700,164,-2328)),
}
NEIGHBORS = ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))

def digest(b):
    return sha256(b).hexdigest()

def require(cond,msg):
    if not cond:
        raise ValueError(msg)

def exact(path, expected):
    raw = path.read_bytes()
    require(digest(raw)==expected, 'unexpected exact source: '+path.name)
    return raw

def read_region(raw):
    packets=records(raw)
    blocks={}
    for key, packet in packets.items():
        cx,cz=-64+key%32,-160+key//32
        for (x,y,z),m in parse_chunk(payload(packet),cx,cz).items():
            blocks[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return packets,blocks


def build(source, approach, proof, out):
    exact(source,SOURCE)
    route = [tuple(p) for p in json.loads(exact(approach,APPROACH))['route'][-80:]]
    dungeon = json.loads(exact(proof,L10))
    require(route[-1]==RIDGE and tuple(dungeon['old_approach'])==RIDGE,'source landmarks drifted')
    with ZipFile(source) as z:
        base = z.read(WORLD+'/'+REGION)
    require(digest(base)==OLD_REGION,'source region drifted')
    packets, old = read_region(base)
    all_ = old|BLOCKS
    require(not BLOCKS.keys()&old.keys(),'existing voxel overwrite')
    for x,y,z in BLOCKS:
        require(any((x+a,y+b,z+c) in old for a,b,c in NEIGHBORS),'floating authored stone')
    def local(b):
        return {p:m for p,m in b.items() if -801<=p[0]<=-594 and -2410<=p[2]<=-2228}
    before, after = local(old), local(all_)
    old_seam = walk(before,RIDGE,OLD_SEAM)
    require(len(old_seam)-1==42,'old terrain seam does not match source proof')
    anchor_chain = [
        RIDGE,OLD_SEAM,LINTEL,COURT,
        tuple(dungeon['entry']), *(tuple(p) for p in dungeon['rooms'].values()),
        tuple(dungeon['return']),LINTEL,RIDGE,
    ]
    signed = set(route)
    lengths = []
    for a,b in zip(anchor_chain,anchor_chain[1:]):
        path = walk(before,a,b)
        signed.update(path)
        require(walk(after,a,b)==path,'original route changed')
        lengths.append(len(path)-1)
    require(all(before.get((x,y-1,z)) is not None and after.get((x,y-1,z))==before.get((x,y-1,z))
                and (x,y,z) not in after and (x,y+1,z) not in after
                and not any((x,y+i,z) in BLOCKS for i in range(-1,4)) for x,y,z in signed),
            'original tread or clearance changed')
    rays = {}
    for label,(feet,target) in VIEWS.items():
        eye = feet[0]+.5,feet[1]+1.62,feet[2]+.5
        to = tuple(n+.5 for n in target)
        away = tuple(2*a-b for a,b in zip(eye,to))
        require(feet in signed,'eye observer is not on the original route')
        require(first_hit(before,eye,to)!=target and first_hit(after,eye,to)==target,
                'not an exposed authored first hit: '+label)
        require(first_hit(after,eye,away) not in BLOCKS,'look-away returned the baffle: '+label)
        rays[label] = {'feet':feet,'eye':eye,'firstHit':target,'meters':round(dist(eye,to),2),'lookAwayRejected':True}
    raw,written = write_packets(base,packets,BLOCKS)
    new_packets,readback = read_region(raw)
    require(readback==all_ and raw[SECTOR:SECTOR*2]==base[SECTOR:SECTOR*2], 'native block or timestamp drift')
    unaffected = sum(new_packets[k]==v for k,v in packets.items())
    require(len(new_packets)==len(packets) and len(packets)-unaffected==written,'overbroad chunk change')
    report = {'schema':'origins/private-whiteout-lee-baffle/1','hostedSha256':SOURCE,
              'sourceRegionSha256':OLD_REGION,'region':REGION,'candidateRegionSha256':digest(raw),
              'sourceApproachProofSha256':APPROACH,'sourceDungeonProofSha256':L10,
              'writtenChunks':written,'existingPacketsUnchanged':unaffected,'addedBlocks':len(BLOCKS),
              'removedOrReplacedBlocks':0,'unchangedExactTravelFeet':len(signed),'preservedApproachSteps':42,
              'anchorChain':anchor_chain,'preservedStepCounts':lengths,'standingEyeRays':rays,
              'serverStarted':False,'defaultSaveChanged':False,'runtimeChanged':False}
    out.mkdir(exist_ok=False)
    content=(json.dumps(report,indent=2)+'\n').encode()
    (out/'Whiteout-Lee-Baffle-Proof.json').write_bytes(content)
    with ZipFile(out/'Whiteout-Lee-Baffle-Private.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'Whiteout-Lee-Baffle-Proof.json',content)
    with ZipFile(out/'Whiteout-Lee-Baffle-Anvil-Audit-Input.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'README.txt',b'Isolated candidate region only. No server launch or installation.\n')
        audit={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(new_packets),
               'dry_blocks':len(readback),'regions':{REGION:{'chunks':len(new_packets),'dry_blocks':len(readback),
                                                             'sha256':digest(raw)}}}
        zip_item(z,'geometry-receipt.json',(json.dumps(audit,indent=2)+'\n').encode())
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('hosted','approach','dungeon','output'):
        p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.hosted,a.approach,a.dungeon,a.output),indent=2))
