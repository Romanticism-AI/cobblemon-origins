"""Audit the exact six-field private Anvil geometry; no usable server save."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from compose_private_two_banks import differential,need,sha,dump,zip_item,audit

PARENT='1eaebc3c238e064db1cee5b144cae3f0418af24d15415518d0c913c106e8cea3'
OUTWASH='72b819f9e4a274559aef514a3a07af9ca3bebb96217d6b075b01703e2bc9684d'
REGION='region/r.-2.1.mca'
BEFORE='2f2f31ef1864fe90c290a56e0a03af61a9947613b5f1d43d12372566e99f0126'
AFTER='7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f'


def compose(base,outwash,java,server_jar,out,receipt):
    need(sha(base.read_bytes())==PARENT,'exact isolated five-field geometry required')
    need(sha(outwash.read_bytes())==OUTWASH,'exact standalone Cistern Outwash required')
    with ZipFile(base) as a, ZipFile(outwash) as b:
        need(b.namelist()==[REGION,'Cistern-Outwash-Proof.json'],'unexpected isolated artifact members')
        meta=json.loads(a.read('geometry-receipt.json'))
        p=json.loads(b.read('Cistern-Outwash-Proof.json'))
        before,after=a.read(REGION),b.read(REGION)
        need((sha(before),sha(after))==(BEFORE,AFTER) and p['sourceRegion']==BEFORE and
             p['candidateRegion']==AFTER and meta['regions'][REGION]['sha256']==BEFORE,
             'exact Emberwell original or reviewed Outwash replacement changed')
        need(len(meta['regions'])==42 and (meta['dry_columns'],meta['dry_blocks'],meta['terrain_chunks'])==
             (768381,5276520,4768),'unexpected initial native totals')
        d=differential(REGION,before,after,expected=(15056,92677,79))
        need((d['added_chunks'],d['preserved_literal_packets'])==(75,124),'old packet lineage changed')
        for k,l in (('dry_columns','new_columns'),('dry_blocks','added_blocks'),('terrain_chunks','added_chunks')):
            meta[k]+=d[l]
        meta['regions'][REGION].update(sha256=AFTER,chunks=203,dry_blocks=231265)
        need((meta['dry_columns'],meta['dry_blocks'],meta['terrain_chunks'])==(783437,5369197,4843),
             'unexpected extended dry inventory')
        with ZipFile(out,'x') as z:
            for name,info in sorted(meta['regions'].items()):
                value=after if name==REGION else a.read(name)
                need(sha(value)==info['sha256'],'unreviewed concurrent region change '+name)
                zip_item(z,name,value)
            zip_item(z,'geometry-receipt.json',dump(meta))
            zip_item(z,'README.txt',b'Private terrain-only six field study. No level metadata, EULA or packs.\n')
    audit(out,java,server_jar)
    proof=dict(schema='origins/private-six-field-outwash/1',sourceArchive=PARENT,
               outwashArchive=OUTWASH,resultArchive=sha(out.read_bytes()),changedRegion=REGION,
               sourceRegion=BEFORE,resultRegion=AFTER,unchangedFromFiveFields=41,officialOfflineMojang=True,
               dryColumns=meta['dry_columns'],dryBlocks=meta['dry_blocks'],nativeChunks=meta['terrain_chunks'],
               lowestAlphaApproval=False,nativeIntegratedPlay=False,nativeAuthentication=False,
               runtimeOrWorldMetadataIncluded=False,publicLaunch=False,additiveDiff=d)
    with receipt.open('xb') as f:f.write(dump(proof))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('base','outwash','out','receipt','server-jar'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--java',required=True)
    compose(**vars(p.parse_args()))
