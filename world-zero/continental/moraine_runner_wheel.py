"""Dry stationary runner wheel for the exact approved Moraine Intake L3."""
from argparse import ArgumentParser
from gzip import decompress
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'platform'),str(ROOT/'wildlife'),str(ROOT/'qa')]
from rimecross_valley import MASK,digest,distances,floors,neighbors,pinned,read,req,zip_item
from moraine_intake_canonical import MAIN,axis,world,fixture_design
from outwash_starter_habitats import voxels_between
import sparse_world as sparse

HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
ROOM='53ee2fb251c29a3e66b4646288777c667cecab1778e277ed32e1dda4101c205f'
RETURN='bc4313e59afcca39f144a9523f58fb0af18e209fa2cfa1e362b5390105cc7858'
PROOF='4fbfebe8fa75cf8df6319f8632ade6673d6f60bc6e4956090d04b5c26876029a'
NATIVE='beea43b5c825021ae99fc33ee442170150b6e71b1b919b0ffdac224a787b9b8d'
REGION='region/r.-4.-3.mca'
HUB=(-1768,84,-1052)
FACE=-1051
SIGHTS={'screen-lever-bearing':((-1794,84,-1091),world((-2,5,13))),
        'settling-gauge-bearing':((-1783,82,-1076),world((5,6,24))),
        'runner-current-bearing':((-1770,81,-1057),world((22,5,48)))}
CAMERAS={'wide-inspection-deck':((-1764,81,-1060),(-1767.5,84.2,-1051.5)),
         'runner-entry':((-1777,81,-1059),(-1767.5,84.1,-1051.5)),
         'runner-control':((-1770,81,-1057),(-1767.5,84.55,-1051.5)),
         'inspection-turn':((-1765,81,-1056),(-1767.5,84.2,-1051.5))}


def eye(p):
    x,y,z=p
    return x+.5,y+1.62,z+.5


def first(blocks,a,b):
    return next((p for p in voxels_between(a,b) if p in blocks),None)


def ornament(old):
    coatings={};projections={}
    # Octagonal runner ring embedded in the back wall. Stepped intake
    # blades lean against one another, rather than becoming a clock face.
    bands={
       81:{-1770:'deepslate_bricks',-1769:'smooth_basalt',-1768:'deepslate_bricks',-1767:'smooth_basalt',-1766:'deepslate_bricks'},
       82:{-1771:'deepslate_bricks',-1770:'polished_tuff',-1769:'copper_block',-1768:'copper_block',-1767:'andesite',-1766:'polished_tuff',-1765:'deepslate_bricks'},
       83:{-1772:'smooth_basalt',-1771:'deepslate_bricks',-1770:'copper_block',-1769:'copper_block',-1768:'andesite',-1767:'polished_tuff',-1766:'copper_block',-1765:'deepslate_bricks',-1764:'smooth_basalt'},
       84:{-1772:'deepslate_bricks',-1771:'polished_tuff',-1770:'copper_block',-1769:'andesite',-1768:'copper_block',-1767:'copper_block',-1766:'copper_block',-1765:'polished_tuff',-1764:'deepslate_bricks'},
       85:{-1772:'smooth_basalt',-1771:'deepslate_bricks',-1770:'copper_block',-1769:'polished_tuff',-1768:'andesite',-1767:'copper_block',-1766:'copper_block',-1765:'deepslate_bricks',-1764:'smooth_basalt'},
       86:{-1771:'deepslate_bricks',-1770:'polished_tuff',-1769:'andesite',-1768:'copper_block',-1767:'copper_block',-1766:'polished_tuff',-1765:'deepslate_bricks'},
       87:{-1770:'deepslate_bricks',-1769:'smooth_basalt',-1768:'deepslate_bricks',-1767:'smooth_basalt',-1766:'deepslate_bricks'},
    }
    for y,row in bands.items():
        for x,m in row.items():
            q=x,y,FACE
            req(old.get(q)=='tuff','Runner ring is not set into the original solid wall')
            # A pale mineral collar separates the runner outline from
            # the existing dark bearing platform and gray rock.
            coatings[q]='calcite' if m in ('deepslate_bricks','smooth_basalt') else m
    for x,y,m in ((-1768,84,'copper_block'),(-1768,85,'polished_tuff'),
                  (-1769,84,'smooth_basalt'),(-1767,84,'smooth_basalt'),
                  (-1769,87,'deepslate_bricks'),(-1767,87,'deepslate_bricks'),
                  (-1771,85,'copper_block'),(-1765,83,'copper_block')):
        q=x,y,FACE-1
        req(q not in old and (x,y,FACE) in old,f'Unsupported runner rotation lip or prior block collision {q}')
        projections[q]=m
    # Two lateral inspection lamps are mounted to the wheel housing.
    # The old cyan return markers remain independent and untouched.
    for x in (-1772,-1764):
        q=x,87,FACE-1
        req(q not in old and (x,87,FACE) in old,'Runner inspection lamp seat unavailable')
        projections[q]='sea_lantern'
    return coatings,projections


def audit(before,tint,added,p):
    main=[world(q) for q in axis(MAIN)]
    anchors={tuple(p['threshold']),tuple(p['return_socket']),tuple(p['entry_contact']),tuple(p['return_contact'])}
    anchors.update(tuple(v) for v in p['control_stances'].values())
    anchors.update(tuple(v['feet']) for v in p['chambers'].values())
    protect={(x,y+h,z) for x,y,z in main for h in (-1,0,1,2)}
    protect|={(x+a,y+h,z+b) for x,y,z in anchors for h in (-1,0,1,2) for a,b in
              ((0,0),(1,0),(-1,0),(0,1),(0,-1))}
    fixture_groups=fixture_design()
    fixtures={world((x,y,z)):m for seq in fixture_groups.values() for x,y,z,m in seq}
    protect|=fixtures.keys()
    req(not protect&(tint.keys()|added.keys()),'Runner art overlaps a control, protection cell, walk, or cue')
    after=before|tint|added
    old,new=floors(before),floors(after)
    control=tuple(p['control_stances']['Runner Ledge'])
    a,b=distances(before,old,control),distances(after,new,control)
    req(a==b and all(set(neighbors(before,old,k))==set(neighbors(after,new,k)) for k in a),'Native walking graph changed')
    req(all(k in b for k in anchors|set(main)),'Canonical dry path cannot be reached')
    req(all(r in neighbors(after,new,q) and q in neighbors(after,new,r) for q,r in zip(main,main[1:])),
        'A reciprocal authored main or escape edge changed')
    for k,v in fixtures.items():
        req(before.get(k)==v==after.get(k),'An original fixed fixture changed')
    cue={}
    for name,(watch,t) in SIGHTS.items():
        aim=tuple(x+.5 for x in t)
        got=first(before,eye(watch),aim)
        req(first(after,eye(watch),aim)==got,'Control eye ray first hit changed')
        cue[name]=dict(target=t,firstHit=got,targetVisible=got==t)
    preserved_lamps={}
    for label,group in zip(SIGHTS,('screen_gantries','settling_gauges','runner_hardware')):
        watch,_=SIGHTS[label]
        visible=0
        for x,y,z,m in fixture_groups[group]:
            if m!='sea_lantern':continue
            t=world((x,y,z));aim=tuple(q+.5 for q in t)
            old_hit=first(before,eye(watch),aim)
            req(old_hit==first(after,eye(watch),aim),'Historic fixture first hit changed')
            visible+=old_hit==t
        preserved_lamps[group]=visible
    req(all(probe['targetVisible'] for probe in cue.values()),'Officially selected control sight witness is occluded')
    ret=tuple(p['return_socket']);entry=tuple(p['threshold'])
    # Restrict to exact original owned dungeon columns as in the source
    # proof so the exterior road cannot shorten the high escape.
    cycle=tuple(x for x in main if x[2]>=-1110)
    req(cycle[0]==entry and cycle[-1]==ret,'Main/return proof endpoints missing')
    visual={}
    for name,(p,aim) in CAMERAS.items():
        req(p in b,'Stock eye not at walkable feet')
        ray=first(after,eye(p),(HUB[0]+.5,HUB[1]+.5,HUB[2]+.01))
        req(ray==HUB,'Runner hub hidden from a standing decision point')
        visual[name]=ray
    return dict(reachableOriginalStances=len(a),walkGraphIdentical=True,protectedCells=len(protect),
        originalFixturesPreserved=len(fixtures),originalControlEyeRays=cue,originalVisibleLampsByControl=preserved_lamps,signedWalkSamples=len(main),
        newRunnerHubSightRays=visual)


def rewrite(raw,packets,overlay):
    from collections import defaultdict
    import zlib
    from galespine_lee_spall import payload,chunk_key
    from offline_anvil import parse_chunk,chunk_nbt,SECTOR
    by=defaultdict(dict)
    for (x,y,z),m in overlay.items():by[x//16,z//16][x%16,y,z%16]='minecraft:'+m
    updated=dict(packets)
    for (cx,cz),target in by.items():
        i=chunk_key(cx,cz)
        p=parse_chunk(payload(packets[i]),cx,cz)
        req(chunk_nbt(cx,cz,p)==payload(packets[i]),'Source packet not canonical')
        data=zlib.compress(chunk_nbt(cx,cz,p|target),9)
        blob=(len(data)+1).to_bytes(4,'big')+b'\x02'+data
        updated[i]=blob+bytes((-len(blob))%SECTOR)
    header=bytearray(SECTOR);sector=2;stream=[]
    for i,p in sorted(updated.items()):
        n=len(p)//SECTOR;req(n<256,'Anvil packet too large')
        header[i*4:i*4+4]=sector.to_bytes(3,'big')+bytes([n])
        stream.append(p);sector+=n
    return bytes(header)+raw[SECTOR:2*SECTOR]+b''.join(stream)


def build(host,room_job,return_job,proof,mask,out,codec=None):
    room=json.loads(pinned(proof.read_bytes(),PROOF))
    mask_raw=decompress(pinned(mask.read_bytes(),MASK))
    ownership=sparse.parse_masks(json.loads(mask_raw))
    known={}
    for path,h in ((room_job,ROOM),(return_job,RETURN)):
        _,chunks=sparse.parse_job(json.loads(pinned(path.read_bytes(),h)),digest(mask_raw),ownership)
        for c in chunks:
            for (x,y,z),m in c.cells.items():known[c.cx*16+x,y,c.cz*16+z]=m.removeprefix('minecraft:')
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:raw=pinned(z.read(REGION),NATIVE)
    a,old=read(raw,(-4,-3))
    req(all(old.get(k)==m for k,m in known.items()),'Exact reviewed Moraine native jobs differ')
    tint,extra=ornament(old)
    info=audit(old,tint,extra,room)
    target=old|tint|extra
    interior={}
    cells={p[::2] for p in known}
    for run,n in ((old,'old'),(target,'new')):
        crop={k:m for k,m in run.items() if k[::2] in cells}
        f=floors(crop)
        e=tuple(room['threshold']);r=tuple(room['return_socket'])
        a0=distances(crop,f,e);b0=distances(crop,f,r)
        req(a0[r]==b0[e]==room['physical_loop_steps'],'Exact dry 140-edge in-room circuit changed')
        interior[n]=a0[r]
    native=rewrite(raw,a,tint|extra)
    b,actual=read(native,(-4,-3)); affected={(x//16)%32+32*((z//16)%32) for x,_,z in tint.keys()|extra.keys()}
    req(actual==target and all(b[k]==v for k,v in a.items() if k not in affected),'Native state mutation outside art proposal')
    info.update(schema='origins/moraine-runner-wheel-offline/1',host=HOST,oldRegion=NATIVE,candidateRegion=digest(native),
        approvedRoom=ROOM,approvedReturn=RETURN,approvedProof=PROOF,recoloredVoxels=len(tint),reliefVoxels=len(extra),
        physicalInteriorLoop=interior,water=False,runtime=False,guardian=False,reward=False,installed=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,native)
        zip_item(z,'Moraine-Runner-Wheel-Proof.json',json.dumps(info,sort_keys=True).encode()+b'\n')
    if codec:
        report=dict(schema='origins.world-zero.offline-anvil-receipt.v1',has_world_metadata=False,
            regions={REGION:dict(sha256=digest(native),chunks=len(b),dry_blocks=len(actual))},
            terrain_chunks=len(b),dry_blocks=len(actual))
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Geometry-only candidate, no world or server metadata.\n')
    return info


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','room_job','return_job','proof','mask','out'):p.add_argument(n,type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
