"""Compose only pinned Gustbreak into the frozen four-fields geometry. No launch."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from compose_private_two_banks import records,coords,sha,dump,zip_item,audit,need
from galespine_lee_spall import payload
from offline_anvil import parse_chunk,SECTOR

PARENT='bd5205afe7ff087a30bc20f289b919515d3295f9dfc63dac09fa0423004aff3a'
REGION='region/r.4.-2.mca'
OLD='4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a'
NEW='7b8c0e5a19a17929f087ffee0e38fb4bf10ac44a06a2ddd0fcb4367d0b3963f9'
CANDIDATE='60f38273fcc9d7d8a76c3ae754f650634a8063b69fc21ca2b768488bc378d7d1'
CANDIDATE_PROOF='b1c5e401421072fafcc6f1655a4a9d32ece09552862f373be7f6636f0606fb90'
NAME='Gustbreak-Moor-Proof.json'


def read_cells(packet,cx,cz):
    return parse_chunk(payload(packet),cx,cz,persistent_spruce=True,extra_dry={'moss_block'})


def delta(before,after):
    old,new=records(before),records(after);rx,rz=coords(REGION)
    need(old.keys()<=new.keys() and before[SECTOR:2*SECTOR]==after[SECTOR:2*SECTOR],
         'Lost exact old chunk or native timestamp table')
    columns=blocks=0;changed=[]
    for i,packet in sorted(new.items()):
        if packet==old.get(i):
            continue
        cx,cz=rx*32+i%32,rz*32+i//32
        a=read_cells(old[i],cx,cz) if i in old else {}
        b=read_cells(packet,cx,cz)
        need(all(b.get(k)==v for k,v in a.items()),'Existing occupied voxel mutated')
        occupied={(x,z) for x,y,z in a}
        additions=b.keys()-a.keys()
        added={(x,z) for x,y,z in additions}
        need(not added&occupied,'Existing occupied native column extended')
        columns+=len(added);blocks+=len(additions);changed.append([cx,cz])
    d={'addedColumns':columns,'addedBlocks':blocks,'newChunks':len(new)-len(old),
       'dirtyChunkCoordinates':changed,'literalOldChunkPackets':len(new)-len(changed),
       'oldVoxelsOverwritten':0}
    need((columns,blocks,len(changed),d['newChunks'],d['literalOldChunkPackets'])==(35640,178619,170,169,203),
         'Exact Gustbreak differential drift')
    return d


def candidate(path):
    need(sha(path.read_bytes())==CANDIDATE,'Only exact reviewed Gustbreak allowed')
    with ZipFile(path) as z:
        need(len(z.namelist())==2 and set(z.namelist())=={REGION,NAME},'Unexpected Gustbreak entries')
        raw,proof=z.read(REGION),z.read(NAME)
    need((sha(raw),sha(proof))==(NEW,CANDIDATE_PROOF),'Gustbreak region/proof hashes differ')
    return raw,json.loads(proof)


def compose(geometry,gustbreak,server_jar,java,out,receipt):
    need(sha(geometry.read_bytes())==PARENT,'Requires exact prior Four Fields geometry')
    need(len({out.resolve(),receipt.resolve()})==2 and not out.exists() and not receipt.exists(),
         'Outputs must be independent new files')
    new,_=candidate(gustbreak)
    with ZipFile(geometry) as z:
        orig=json.loads(z.read('geometry-receipt.json'))
        regions=orig['regions']
        need(len(regions)==42 and len(z.namelist())==44 and
             set(z.namelist())=={'README.txt','geometry-receipt.json',*regions},'Not pure 42-region geometry')
        need((orig['terrain_chunks'],orig['dry_blocks'],orig['dry_columns'])==(4599,5097901,732741),'Parent inventory drift')
        old=z.read(REGION)
        need(sha(old)==regions[REGION]['sha256']==OLD,'Parent Gustbreak source region mismatch')
        d=delta(old,new)
        r=regions[REGION]
        r.update(sha256=NEW,chunks=r['chunks']+d['newChunks'],dry_blocks=r['dry_blocks']+d['addedBlocks'])
        for k,src in [('terrain_chunks','newChunks'),('dry_blocks','addedBlocks'),('dry_columns','addedColumns')]:
            orig[k]+=d[src]
        need((orig['terrain_chunks'],orig['dry_blocks'],orig['dry_columns'])==(4768,5276520,768381),
             'Combined region inventory drift')
        with ZipFile(out,'x') as final:
            for name,item in sorted(regions.items()):
                raw=new if name==REGION else z.read(name)
                need(sha(raw)==item['sha256'],'Region dictionary disagrees at '+name)
                zip_item(final,name,raw)
            zip_item(final,'geometry-receipt.json',dump(orig))
            zip_item(final,'README.txt',z.read('README.txt'))
    with ZipFile(geometry) as a,ZipFile(out) as b:
        a_names=set(a.namelist());b_names=set(b.namelist())
        need(a_names==b_names and [n for n in sorted(a_names) if a.read(n)!=b.read(n)]==['geometry-receipt.json',REGION],
             'Unexpected runtime data or non-target entry changed')
    audit(out,java,server_jar)
    data={'schema':'origins/private-gustbreak-five-fields-geometry/1','sourceGeometry':PARENT,
          'candidateArchive':CANDIDATE,'candidateProof':CANDIDATE_PROOF,'sourceRegion':OLD,'resultRegion':NEW,
          'regionPath':REGION,'outputGeometry':sha(out.read_bytes()),'unchangedParentRegions':41,
          'nativeChunks':orig['terrain_chunks'],'savedColumns':orig['dry_columns'],'dryBlocks':orig['dry_blocks'],
          'differential':d,'officialOfflineMojangDecode':True,'hasWorldMetadataOrPacks':False,
          'nativeWalkVerified':False,'serverStarted':False,'launchReady':False}
    with receipt.open('xb') as f:
        f.write(dump(data))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('geometry','gustbreak','server-jar','out','receipt'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--java',required=True)
    compose(**vars(p.parse_args()))
