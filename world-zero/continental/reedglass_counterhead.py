"""Read-only exact native art for Reedglass Sluice's Diversion Gallery."""
from argparse import ArgumentParser
from gzip import decompress
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'platform'),str(ROOT/'wildlife'),str(ROOT/'qa')]
from rimecross_valley import (MASK,digest,distances,floors,neighbors,pinned,read,req,write_packets,zip_item)
from reedglass_sluice_l3 import ACTORS,CUES,JOIN,CONTACT,ROAD,SILL,LOWER,RETURN,cross
from compose_landscape_review import decoded
from outwash_starter_habitats import voxels_between
import sparse_world as sparse

PARENT='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
JOB='6abdbc57c1f85cb05fb67781926e1d405f042b91f54b2161c4a8d3d16357df34'
PROOF='f84913de5014ad7353e5ac52df0128f4145d3215f817902438584b444d8a3abf'
NATIVE='4a8fa305426aff7f5f7580cbfe37c52429b77a8163e1a7a29ee72446e782176f'
EXTERIOR='276f2646aed6c031a6662b0cea0ce8ceb6c5b227002cd3b5d8858a33c5fdb9b6'
REGION='region/r.2.1.mca'
FRONT='region/r.3.1.mca'
CAMERAS={'north-inspection':(ACTORS['test'],(1520.5,70.3,673.5)),
         'south-channel':((1521,68,678),(1520.5,70.4,673.5)),
         'intake-descent':((1526,68,669),(1520.5,70.8,673.5))}


def ornament(cells):
    added={}
    def put(x,y,z,m):
        q=x,y,z
        req(q not in cells and q not in added,f'Counterhead would overwrite native floor or marker {q}')
        added[q]=m
    # The original low beam remains the sill. A genuine overhead cap
    # hangs from known roof blocks, with shafts directly coupling the old
    # copper bar to the counterweights. North and south channels stay dry.
    for x in range(1517,1524):
        req((x,73,673) in cells,'New head has no original roof bearing')
        put(x,72,673,'deepslate_bricks' if x in (1517,1523) else
            'smooth_basalt' if x in (1518,1522) else 'copper_block')
    for x in (1518,1522):
        req(cells.get((x,69,673))=='copper_block','Original sluice beam changed')
        put(x,70,673,'smooth_basalt')
        put(x,71,673,'copper_block')
        put(x,72,672,'sea_lantern')
        put(x,72,674,'sea_lantern')
    for x in (1519,1520,1521):
        put(x,71,673,'smooth_basalt' if x==1520 else 'tuff_bricks')
    return added


def rays(a,b):
    return voxels_between(a,b)


def first(blocks,a,b):
    return next((p for p in rays(a,b) if p in blocks),None)


def eye(p):
    x,y,z=p
    return x+.5,y+1.62,z+.5


def audit(old,addition,proof):
    after=old|addition
    walks=[[(x,y,z) for (x,z),y in cross(track).items()] for track in (SILL,LOWER,RETURN)]
    anchors=[tuple(y) for y in proof['anchors'].values()]+[JOIN,CONTACT,ROAD]
    protect={(x,y+h,z) for lane in walks for x,y,z in lane for h in (-1,0,1,2)}
    protect|={(x+a,y+h,z+b) for x,y,z in anchors for a,b in ((0,0),(1,0),(-1,0),(0,1),(0,-1)) for h in (-1,0,1,2)}
    protect|={tuple(p) for p in proof['return_lamps']}|{tuple(p) for p in proof['visible_markers'].values()}
    req(not protect&addition.keys(),'A control, lamp, or signed lane crosses new visual assets')
    og,ng=floors(old),floors(after)
    base=distances(old,og,ACTORS['test'])
    revised=distances(after,ng,ACTORS['test'])
    req(base==revised and all(set(neighbors(old,og,p))==set(neighbors(after,ng,p)) for p in base),
        'Exact dry old movement graph changed')
    req(all(p in revised for lane in walks for p in lane) and all(p in revised for p in anchors),'Signed traverses lost')
    blocker={(x,y,z):'stone' for x in range(1507,1510) for z in range(668,677) for y in range(69,73)}
    copies=[]
    for cells in (old,after):
        blocked=cells|blocker
        detour=distances(blocked,floors(blocked),ACTORS['guardian'])
        req(all(p in detour for p in [ROAD,ACTORS['return'],ACTORS['entry'],*walks[-1]]),'Encounter plane traps the player')
        copies.append(detour[ROAD])
    req(copies[0]==copies[1]==proof['physical_return_road_steps_when_gate_blocked'],'Physical independent return changed')
    watchers={}
    for name,observed,hit in CUES:
        aim=tuple(h+.5 for h in hit)
        req(first(old,observed,aim)==hit==first(after,observed,aim) and after[hit]=='sea_lantern',
            f'Signed native cue changed: {name}')
        watchers[name]=hit
    lamp=tuple(proof['flood_datum']['lamp'])
    for name,p in proof['flood_datum']['observers'].items():
        aim=tuple(h+.5 for h in lamp)
        original_hit=first(old,eye(p),aim)
        req(original_hit==first(after,eye(p),aim),'Flood Datum ray changed')
        watchers[name]=dict(target=lamp,actualFirstHit=original_hit,targetVisible=original_hit==lamp)
    for name,a,b in (('entrance',(1547.5,70.62,672.5),(1541.5,70.7,672.5)),
                     ('encounter',(1510.5,70.62,672.5),(1507.5,70.7,672.5))):
        req(first(old,a,b)==first(after,a,b) is None,f'Known doorway ray closed: {name}')
    new_lamps=[p for p,m in addition.items() if m=='sea_lantern']
    character={}
    for name,(p,aim) in CAMERAS.items():
        req(p in revised,f'Stock camera stance is inaccessible: {name}')
        targets=[point for point in new_lamps if first(after,eye(p),tuple(v+.5 for v in point))==point]
        req(targets,f'No new mechanical head visible: {name}')
        character[name]=targets
    return dict(reachableOldStances=len(base),allMovementEdgesIdentical=True,protectedCells=len(protect),
                signedDryPathStances=[len(w) for w in walks],oldMarkerRays=watchers,
                dryExitRoadEdgesWhenEncounterOccluded=copies[1],newHeadRays=character)


def build(host,job,proof,mask,out,codec=None):
    layout=json.loads(pinned(job.read_bytes(),JOB))
    receipt=json.loads(pinned(proof.read_bytes(),PROOF))
    mask_doc=decompress(pinned(mask.read_bytes(),MASK))
    owned=sparse.parse_masks(json.loads(mask_doc))
    _,chunks=sparse.parse_job(layout,digest(mask_doc),owned)
    approved={(c.cx*16+x,y,c.cz*16+z):m.removeprefix('minecraft:') for c in chunks for (x,y,z),m in c.cells.items()}
    pinned(host.read_bytes(),PARENT)
    with ZipFile(host) as z:
        prior=pinned(z.read(REGION),NATIVE)
        front=pinned(z.read(FRONT),EXTERIOR)
    a,room=read(prior,(2,1));_,exterior=decoded(front,3,1,plants=True)
    old=room|{p:m for p,m in exterior.items() if m not in {"short_grass","fern"}}
    req(all(old.get(k)==v for k,v in approved.items()),'Exact approved Reedglass job differs from native archive')
    added=ornament(old);info=audit(old,added,receipt)
    req(all((x//512,z//512)==(2,1) and owned['zapdos'].get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,y,z in added),
        'Native candidate leaves exact approved realm')
    native,n=write_packets(prior,a,added)
    b,new=read(native,(2,1))
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in added}
    req(new==room|added and n==len(touched) and all(b[k]==v for k,v in a.items() if k not in touched),
        'Non-additive or unapproved native overlay')
    info.update(schema='origins/reedglass-counterhead-offline/1',host=PARENT,previousRegion=NATIVE,
                candidateRegion=digest(native),entranceRegionUnchanged=EXTERIOR,sourceJob=JOB,sourceProof=PROOF,
                addedVoxels=len(added),water=False,runtime=False,guardian=False,reward=False,installed=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,native)
        zip_item(z,'Reedglass-Counterhead-Proof.json',json.dumps(info,sort_keys=True).encode()+b'\n')
    if codec:
        report=dict(schema='origins.world-zero.offline-anvil-receipt.v1',regions={REGION:dict(sha256=digest(native),
            chunks=len(b),dry_blocks=len(new))},terrain_chunks=len(b),dry_blocks=len(new),has_world_metadata=False)
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Reedglass visual-only candidate, no installation or world metadata.\n')
    return info


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','job','proof','mask','out'):p.add_argument(n,type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
