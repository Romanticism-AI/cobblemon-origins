"""Extend the exact terrain-only three-realm survey with original walked Slatewake."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from compose_private_two_banks import RIME_REGION, RIME_NEW, differential, need, sha, dump, zip_item, audit

TRIPLE_GEOMETRY='a9b9f8f0c280701109ef1e0399f4660897556c5a722e1c3ffbb8466e3915877e'
SLATE_ARCHIVE='7825d02f4e05dd8466178c13f4b245d2b66dd435d766af5621553c3679d8bc0e'
SLATE_REGION='30725f1241859007f5f146e886b9ed4cfa445a7d4c87bd04dd25440665c1d8ab'
SLATE_NATIVE='abfae7e099ef7a1273312a317f2538e50362cedd795f8c80d3fc5113fc0293bb'


def compose(triple,slatewake,server_jar,java,out,receipt):
    need(sha(triple.read_bytes())==TRIPLE_GEOMETRY,'exact offline three-expansion input required')
    need(sha(slatewake.read_bytes())==SLATE_ARCHIVE,'only original walked Slatewake; no architecture alternate')
    with ZipFile(triple) as parent, ZipFile(slatewake) as patch:
        meta=json.loads(parent.read('geometry-receipt.json'))
        need(patch.namelist()==[RIME_REGION,'Slatewake-Basin-Proof.json'],'unexpected Slatewake member set')
        need(len(meta['regions'])==42 and meta['terrain_chunks']==4373 and
             meta['dry_blocks']==4793864 and meta['dry_columns']==683332,'unexpected parent inventory')
        before,after=parent.read(RIME_REGION),patch.read(RIME_REGION)
        need(sha(before)==RIME_NEW and sha(after)==SLATE_REGION and
             meta['regions'][RIME_REGION]['sha256']==RIME_NEW,'exact original Rimefold ancestry required')
        d=differential(RIME_REGION,before,after,expected=(49409,304037,229))
        need(d['added_chunks']==226 and d['preserved_literal_packets']==168,'unexpected retained Rimefold packets')
        row=meta['regions'][RIME_REGION]
        row.update(sha256=SLATE_REGION,chunks=row['chunks']+d['added_chunks'],dry_blocks=row['dry_blocks']+d['added_blocks'])
        for key,value in (('terrain_chunks','added_chunks'),('dry_blocks','added_blocks'),('dry_columns','new_columns')):
            meta[key]+=d[value]
        need((meta['terrain_chunks'],meta['dry_blocks'],meta['dry_columns'])==(4599,5097901,732741),
             'extended native geometry totals differ')
        with ZipFile(out,'x') as z:
            for name,item in sorted(meta['regions'].items()):
                data=after if name==RIME_REGION else parent.read(name)
                need(sha(data)==item['sha256'],'unchanged original/triple region mismatch')
                zip_item(z,name,data)
            zip_item(z,'geometry-receipt.json',dump(meta))
            zip_item(z,'README.txt',b'Private geometry-only Slatewake realm expansion. No world metadata, packs or launch.\n')
    audit(out,java,server_jar)
    proof={'schema':'origins/private-slatewake-terrain-composition/1','sourceTriple':TRIPLE_GEOMETRY,
           'sourceSlatewakeCandidate':SLATE_ARCHIVE,'rimefoldSourceRegion':RIME_NEW,'resultRegion':SLATE_REGION,
           'separatelyWalkedOriginalSlatewake':SLATE_NATIVE,'geometryArchive':sha(out.read_bytes()),
           'unchangedFromTripleRegions':41,'unchangedFromBaseSixRegions':39,
           'compatibleWithLeeVariant':False,'nativeCombinedPlayVerified':False,'launchReady':False,
           'savedColumns':meta['dry_columns'],'dryBlocks':meta['dry_blocks'],'nativeChunks':meta['terrain_chunks'],
           'officialOfflineMojangDecode':True,'onlyRegionDiff':d}
    with receipt.open('xb') as f:f.write(dump(proof))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for s in ('triple','slatewake','server-jar','out','receipt'):p.add_argument('--'+s,type=Path,required=True)
    p.add_argument('--java',required=True)
    compose(**vars(p.parse_args()))
