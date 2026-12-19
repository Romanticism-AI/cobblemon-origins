"""Mark the exact Dove Gully south return with flush trail stones, offline only."""
import argparse
import json
from math import floor
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from dove_gully_native_join import (
    REGION, PATCH_OWNER, native_packet, compose_packets, digest, pin, need,
    records, payload, parse_chunk, chunk_nbt, chunk_key, window_block_model,
    stance_graph, zip_item, audit,
)

BANK_ARCHIVE = 'ae717d57982e52163d7c042ecaf335e25b332bde75b41ab2c1b1d51c96b71695'
BANK_PROOF = 'e871e50185ec1852cc68b6fe74e97f98a6a04c13d6fa6109078170278670a8ce'
TRAIL_MATERIAL = 'minecraft:polished_tuff'


def visible(blocks, stand, support):
    eye = (stand[0]+.5,stand[1]+1.62,stand[2]+.5)
    mark = (support[0]+.5,support[1]+1.001,support[2]+.5)
    # Dense conservative sampling to the stone's top center. The target is
    # above the stone, so every sampled position should remain above ground.
    for i in range(1,257):
        q = tuple(floor(a+(b-a)*i/256) for a,b in zip(eye,mark))
        if q in blocks:
            return False
    return True


def design(blocks, route):
    graph = stance_graph(blocks)
    need(len(route)==95 and len(set(route))==len(route), 'wrong exact south approach')
    needs=[]
    for i,p in enumerate(route):
        x,y,z=p
        need(y in graph.get((x,z),()), 'return requires an authored dry floor')
        if i:
            a,b,c=route[i-1]
            need(abs(x-a)+abs(z-c)==1 and abs(y-b)<=1, 'not a reciprocal dry grade')
        needs.append((x,y-1,z))
    # From the landing toward Ashford Road only: take the longest visible
    # hop, keeping the natural slope rather than marking every metre.
    mandatory={0}
    j=0
    while j<len(route)-1:
        choices=[k for k in range(j+1,min(j+9,len(route))) if visible(blocks,route[j],needs[k])]
        need(bool(choices), 'marker cannot be seen around the exact grade')
        j=max(choices)
        mandatory.add(j)
    additions={needs[i]:TRAIL_MATERIAL for i in sorted(mandatory)
               if blocks[needs[i]]!=TRAIL_MATERIAL.removeprefix('minecraft:')}
    need(12<=len(additions)<=47, f'unexpected trail stone cadence: {len(additions)}')
    after=blocks|{p:TRAIL_MATERIAL.removeprefix('minecraft:') for p in additions}
    need(stance_graph(after)==graph, 'flush stones changed the dry stance graph')
    return additions, sorted(mandatory)


def build(archive, proof, out, jar, java):
    pin(archive,BANK_ARCHIVE)
    witness=json.loads(pin(proof,BANK_PROOF))
    with ZipFile(archive) as src:
        old_native=src.read(REGION)
    old=records(old_native)
    route=[tuple(p) for p in witness['southIndependentRetreat']]
    blocks=window_block_model({PATCH_OWNER:old})
    additions, indices=design(blocks,route)
    revised=dict(old)
    touched={}
    for (x,y,z),material in additions.items():
        touched.setdefault((x//16,z//16),{})[x%16,y,z%16]=material
    for (cx,cz),replace in touched.items():
        key=chunk_key(cx,cz)
        raw=payload(old[key])
        cells=parse_chunk(raw,cx,cz)
        need(cells.keys()>=replace.keys() and chunk_nbt(cx,cz,cells)==raw, 'unexpected trail stone source')
        revised[key]=native_packet(chunk_nbt(cx,cz,cells|replace))
    native=compose_packets(old_native,revised)
    reread=records(native)
    need(reread==revised and native[4096:8192]==old_native[4096:8192], 'native packets or timestamps changed')
    need(sum(old[k]!=reread[k] for k in old)==len(touched), 'additional chunk packet changed')
    changed=window_block_model({PATCH_OWNER:reread})
    need(changed.keys()==blocks.keys() and {k for k in changed if changed[k]!=blocks[k]}==additions.keys(),
         'trail re-read changed extra terrain')
    geom={'schema':'origins.world-zero.offline-anvil-receipt.v1',
          'regions':{REGION:{'sha256':digest(native),'chunks':len(reread),
                             'dry_blocks':sum(len(parse_chunk(payload(p),-128+i%32,32+i//32)) for i,p in reread.items())}},
          'terrain_chunks':len(reread)}
    geom['dry_blocks']=geom['regions'][REGION]['dry_blocks']
    report={'schema':'origins/dove-gully-south-return-trail/1','bankArchiveSHA256':BANK_ARCHIVE,
            'routeEdges':len(route)-1,'retreatRoad':route[-1],'landing':route[0],
            'flushMarkerBlocks':len(additions),'markerRouteIndices':indices,
            'changedChunkPackets':len(touched),'untouchedChunkPackets':len(old)-len(touched),
            'dryStancesUnchanged':True,'runtimeInstalled':False,'clientVerified':False}
    need(not out.exists() and not out.is_symlink(),'choose new output')
    with TemporaryDirectory(dir=out.parent) as temp:
        candidate=Path(temp)/'Dove-Gully-South-Return-Trail-OFF.zip'
        with ZipFile(candidate,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',(json.dumps(geom,indent=2,sort_keys=True)+'\n').encode())
            zip_item(z,'README.txt',b'Offline terrain region only; not a save, launch, or gameplay release.\n')
        audit(candidate,java,jar)
        report['officialMojangAnvilReadPassed']=True
        report['archiveSHA256']=digest(candidate.read_bytes())
        out.mkdir()
        (out/candidate.name).write_bytes(candidate.read_bytes())
        (out/'Dove-Gully-South-Return-Trail-Proof.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for a in ('archive','proof','out','server-jar'):
        p.add_argument('--'+a,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    print(build(a.archive,a.proof,a.out,a.server_jar,a.java))
