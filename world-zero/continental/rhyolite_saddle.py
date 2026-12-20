"""Grade a five-column dry saddle across one exact Moltres substrate seam."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'platform'),str(ROOT/'qa')]
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from frostpine_deadice_fan import write_packets
from rimefold_basin import digest,pinned,req,zip_item
from rimecross_valley import floors,neighbors,top

PARENT='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
SIBLINGS='526e44589aa5dcd57e1a6c8298f16fb4e11599c556d6bf3efb57ef25c9801f3d'
UNION='5bd3ecb106764be5ded388132850e2f3ecec9fbc11c4d2b8a39eedf440d5f32b'
REVIEW='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REGION='region/r.-2.4.mca'
NATIVE='c714025ac3873d4f5454e3eb479cd52533ebdb5894fbae13b3518fa5e77c59fb'
SEAM=(-42,140,'south',-42,141)
NORTH,SOUTH=2253,2262
WIDTH=range(-669,-664)
SHOULDER=(-670,-664)

def surface_window(packets):
    cells={}
    # Geometry audit need only the neighbouring packets; archive verification
    # checks unchanged old bytes separately outside the local edit.
    for i,p in packets.items():
        cx,cz=-64+i%32,128+i//32
        if not (-43<=cx<=-41 and 139<=cz<=142):continue
        for (x,y,z),m in parse_chunk(payload(p),cx,cz,persistent_spruce=True,
                                      wetland_plants=True,extra_dry={'moss_block'}).items():
            cells[x+16*cx,y,z+16*cz]=m.removeprefix('minecraft:')
    return cells


def geometry(before,authored,owned):
    occupied=top(before)
    add={};tracks=[]
    for x in (*WIDTH,*SHOULDER):
        north,south=occupied.get((x,NORTH)),occupied.get((x,SOUTH))
        req(north is not None and south is not None,'Physical bank missing')
        req((x,north,NORTH) not in authored and (x,south,SOUTH) in authored,'Banks reversed or preexisting gap')
        req(abs(north-south)<SOUTH-NORTH,'Banks too steep')
        track=[(x,north+1,NORTH)]
        for z in range(NORTH+1,SOUTH):
            # Five ordinary parallel dry lines. Shoulders sit just below
            # the narrowest tread edge and widen into the two existing screes.
            if x in SHOULDER and not 2255<=z<=2260:continue
            req((x,z) not in occupied,'New footing collides with existing column')
            req(owned.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'Connector leaves Moltres')
            y=round(north+(south-north)*(z-NORTH)/(SOUTH-NORTH))
            if x in SHOULDER:y-=2+(z%2)
            base=11+((x+2*z)%3)
            for h in range(y-base,y+1):
                variant=(x+abs(z-NORTH-4))%7
                mat='tuff' if variant in (1,2) else ('basalt' if variant==5 else 'andesite')
                add[x,h,z]=mat if h>=y-2 else 'andesite'
            track.append((x,y+1,z))
        track.append((x,south+1,SOUTH))
        if x in WIDTH:tracks.append(track)
    merged=before|add
    f=floors(merged)
    def safe(a,b):
        return b in neighbors(merged,f,a) and a in neighbors(merged,f,b)
    req(all(safe(a,b) for path in tracks for a,b in zip(path,path[1:])), 'A lane cannot be traversed both ways')
    req(all(safe(a,b) for p,q in zip(tracks,tracks[1:]) for a,b in zip(p,q)), 'Lane widths are broken by height discontinuity')
    return add,tracks


def make(host,siblings,union,mask,out,full):
    from gzip import decompress
    from sparse_world import parse_masks
    owned=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['moltres']
    for f,h in ((host,PARENT),(siblings,SIBLINGS),(union,UNION)):pinned(f.read_bytes(),h)
    with ZipFile(host) as parent,ZipFile(siblings) as pair,ZipFile(union) as joined:
        seams=json.loads(pair.read('substrate-receipt.json'))['realms']['moltres']['detachedSeams']
        req(list(SEAM) in seams,'Source seam receipt no longer identifies this bank')
        prior=records(parent.read(REGION))
        raw=pinned(joined.read(REGION),NATIVE)
        req(raw==pair.read(REGION),'Matched native sibling differs from union')
        before=records(raw)
        original=surface_window(prior)
        local=surface_window(before)
        add,lanes=geometry(local,original,owned)
        native,count=write_packets(raw,before,add)
        packets=records(native)
        touched={(x//16)%32+32*((z//16)%32) for x,_,z in add}
        req(local|add==surface_window(packets) and len(touched)==count,'Native geometry changed outside addition')
        req(native[4096:8192]==raw[4096:8192] and
            all(packets[k]==v for k,v in before.items() if k not in touched),'Unexpected existing packet drift')
        receipt=json.loads(joined.read('geometry-receipt.json'))
        proof=dict(schema='origins/rhyolite-saddle-local-review/1',host=PARENT,substrate=UNION,siblings=SIBLINGS,
            sourceRegion=NATIVE,candidateRegion=digest(native),region=REGION,sourceSeam=SEAM,
            newColumns=len({p[::2] for p in add}),newBlocks=len(add),fiveLaneTread=lanes,
            crossEdges=(len(lanes)-1)*len(lanes[0]),nativePacketsChanged=count,nativePacketsPreserved=len(before.keys()-touched),
            originalVoxelMutations=0,centerOld=lanes[2][-1],centerNew=lanes[2][0],
            installed=False,serverStarted=False,nativePlayer=False)
        # All unaffected regions are copied byte-for-byte into a geometry
        # comparison for full global route and stock codec replay.
        old=receipt['regions'][REGION]
        req(old['sha256']==NATIVE,'Wrong regional receipt')
        receipt['regions'][REGION]=dict(sha256=digest(native),dry_blocks=old['dry_blocks']+len(add),chunks=len(packets))
        receipt['terrain_chunks']+=len(packets)-old['chunks']
        receipt['dry_blocks']+=len(add)
        receipt['composition']={'onlyChangedMember':REGION,'otherRegionMembersUnchanged':len(receipt['regions'])-1,
            'substrate':UNION,'visualApproval':False,'notAPlayableSave':True}
        with ZipFile(full,'x') as dst:
            for n,state in sorted(receipt['regions'].items()):
                member=pinned(native if n==REGION else joined.read(n),state['sha256'])
                zip_item(dst,n,member)
            zip_item(dst,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n')
            zip_item(dst,'README.txt',b'Geometry-only comparison; DO NOT INSTALL. No runtime content.\n')
        proof['comparison']=digest(full.read_bytes())
        with ZipFile(out,'x') as dst:
            zip_item(dst,REGION,native)
            zip_item(dst,'Rhyolite-Saddle-Proof.json',json.dumps(proof,sort_keys=True).encode()+b'\n')
    return proof


def route_review(comparison,waypoints,proof):
    from compare_landscape_routes import CENTRAL,load_bits,feet_masks,distances
    rows=json.loads(pinned(waypoints.read_bytes(),REVIEW))['candidateWaypoints']
    allbits=load_bits(comparison,proof['comparison'])
    feet=feet_masks(allbits)
    central,_=distances(allbits,feet,CENTRAL,{tuple(w['feet']) for w in rows})
    homes={w['realm']:tuple(w['feet']) for w in rows if w['category']=='sanctuary'}
    progress={}
    for realm,start in homes.items():
        selection=[w for w in rows if w['realm']==realm]
        domestic,_=distances(allbits,feet,start,{tuple(w['feet']) for w in selection})
        for w in selection:
            pos=tuple(w['feet'])
            req(central[pos]==w['steps_from_archive'] and domestic[pos]==w['steps_from_sanctuary'],
                f'Original waypoint distance changed: {w["id"]}')
        progress[realm]={w['level']:domestic[tuple(w['feet'])] for w in selection if w['category']=='dungeon'}
    molten={r['id']:tuple(r['feet']) for r in rows if r['realm']=='moltres'}
    old,new=tuple(proof['centerOld']),tuple(proof['centerNew'])
    near={}
    for name in ('blackglass_hoist','clinker_lee'):
        found,_=distances(allbits,feet,molten[name],{old,new})
        near[name]={'oldBank':found[old],'substrateBank':found[new]}
    req(all(near[k]['substrateBank']>near[k]['oldBank'] for k in near),'Saddle does not lead off existing route')
    return {'waypointsPreserved':len(rows),'twoDistancesEach':True,'progression':progress,
            'signedConnections':near,'candidate':proof['comparison'],'nativePlayer':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','siblings','union','mask','out','full'):p.add_argument(n,type=Path)
    p.add_argument('--route-reference',type=Path)
    p.add_argument('--route-proof',type=Path)
    a=p.parse_args()
    if (a.route_reference is None)!=(a.route_proof is None):
        p.error('Supply both route reference and output path or neither')
    proof=make(a.host,a.siblings,a.union,a.mask,a.out,a.full)
    print(json.dumps(proof,indent=2))
    if a.route_reference:
        review=route_review(a.full,a.route_reference,proof)
        with a.route_proof.open('x') as dst:json.dump(review,dst,indent=2);dst.write('\n')
