"""Stage the exact reviewed plinth as an external OFF-only region overlay."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json

from emberwell_overflow import read
from emberwell_cistern_throat import exact_walk
from moltres.emberwell_firecrest import sculpture,OBSERVERS,VIEWS
from driftbreak_cornice import first_hit
from offline_anvil import SECTOR
from rimefold_basin import write_packets,zip_item

TWELVE='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
BROAD='2133b3bc46ba7038c3a30267c30eb8d48e1ee3af8ca611bd6a0b5a490c21a03e'
SOURCE='1dc9ff2bbfe4da269e682a779cf8e3837d71388bda016cf64ec31adbc8b4569c'
REGION='region/r.-2.1.mca'
ROUTE={'AshfordGate':(-896,101,640),'OldJunction':(-896,98,614),'DryWell':(-896,104,690),
       'CisternWest':(-905,104,682),'CisternEast':(-879,104,673),'Lookout':(-883,104,665)}
EXPECTED=(33,59,17,18,17,21)
EXACT={ (x,y,692):('polished_tuff' if y==105 else 'blackstone' if y==104 else 'basalt')
        for x in range(-900,-891) for y in range(101,106) }

def H(data):return sha256(data).hexdigest()
def require(ok,reason):
    if not ok:raise ValueError(reason)

def build(base,out):
    h=H(base.read_bytes())
    require(h in {TWELVE,BROAD},'Unreviewed geometry archive: exact Twelve or Broad required')
    with ZipFile(base) as z:raw=z.read(REGION)
    require(H(raw)==SOURCE,'Exact Emberwell region pin required')
    packets,old=read(raw)
    before_ray={}; after_ray={}; art=sculpture()
    require(len(art)==64 and art.items()<=old.items(),'Firecrest missing or altered')
    require(EXACT.keys().isdisjoint(old) and len(EXACT)==45,'Altar patch overlaps existing terrain')
    anchors={(x,y,z) for x,y,z in EXACT if (x,y,z-1) in old}
    require(len(anchors)>=27 and all(any((x,y,692) in anchors for y in range(101,104))
             for x in range(-900,-891)),'Proposal does not attach to enough original foundational masonry')
    new,touched=write_packets(raw,packets,EXACT)
    now,decoded=read(new)
    delta={i for i,p in now.items() if packets.get(i)!=p}
    require(decoded==old|EXACT and set(now)==set(packets) and len(delta)==touched and
            raw[SECTOR:2*SECTOR]==new[SECTOR:2*SECTOR],'Non-altar packet changes')
    require(art.items()<=decoded.items(),'Existing Firecrest material changed')
    old_walk=exact_walk(old);new_walk=exact_walk(decoded)
    require(old_walk==new_walk and len(new_walk)==37202,'Any new wayfinding-step link or old reachable route change')
    require(tuple(new_walk[p] for p in ROUTE.values())==EXPECTED,'Protected route distances failed')
    require(all(decoded.get((x,103,z))=='polished_tuff' and all((x,y,z) not in decoded for y in range(104,108))
                for x in range(-898,-893) for z in range(671,676)),
            '5×5 arrival floor or 100 over-pad air blocks changed')
    for feet in OBSERVERS:
        x,y,z=feet;e=(x+.5,y+1.62,z+.5);far=(x+.5,y+1.62,712.5)
        require(first_hit(old,e,far) is None and first_hit(decoded,e,far)==(-896,105,692),
                'Need old aperture and new terminal cap from both exact positions')
        for aim in VIEWS.values():
            dest=tuple(v+.5 for v in aim)
            require(first_hit(old,e,dest)==first_hit(decoded,e,dest)==aim,'Protected historic relief ray changed')
        before_ray[str(feet)]=None;after_ray[str(feet)]=(-896,105,692)
    proof=dict(schema='origins/private-emberwell-firecrest-terminus/1',sourceGeometry=h,otherReviewedGeometry=(BROAD if h==TWELVE else TWELVE),
      sourceRegion=SOURCE,candidateRegion=H(new),region=REGION,footprintXZ=(-900,692,-892,692),addedBlocks=45,oldBlocksReplaced=0,
      materials={'basalt':27,'blackstone':9,'polished_tuff':9},historicFirecrestBlocks=64,
      oldStructuralFaceContacts=len(anchors),changedChunkPackets=sorted(delta),unchangedChunkPackets=len(packets)-touched,
      identicalReachableDistances=37202,northExitRevealed=False,canonicalSpawnUnchanged=True,arrival5x5And100Air=True,
      exactRouteDistances=dict(zip(ROUTE,EXPECTED)),oldForwardEyeRays=before_ray,newForwardEyeRays=after_ray,
      firecrestHeadWingRaysUnchanged=True,installed=False,gameServerStarted=False)
    out.mkdir()
    with ZipFile(out/'Emberwell-Act-of-Arrival-OFF.zip','x') as z:
        zip_item(z,REGION,new)
        zip_item(z,'Emberwell-Terminus-Proof.json',(json.dumps(proof,indent=2)+'\n').encode())
    with ZipFile(out/'Emberwell-Terminus-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,new)
        zip_item(z,'geometry-receipt.json',json.dumps(dict(
          schema='origins.world-zero.offline-anvil-receipt.v1',terrain_chunks=len(now),dry_blocks=len(decoded),
          regions={REGION:dict(chunks=len(now),dry_blocks=len(decoded),sha256=H(new))})).encode())
        zip_item(z,'README.txt',b'Exact private geometry only: no installation or game data.')
    print(json.dumps(proof,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('base','out'):p.add_argument(n,type=Path)
    build(**vars(p.parse_args()))
