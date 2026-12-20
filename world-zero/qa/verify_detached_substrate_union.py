"""Verify all detached substrate packets and write a deterministic three-realm codec fixture."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import gzip
import json

from verify_detached_substrate import digest,require,name_info,regions,records,payload,owners,parse_chunk,LATE_FRONTS

STEPPING=((-1,0,'west'),(1,0,'east'),(0,-1,'north'),(0,1,'south'))
EXPECTED={'articuno':(3589,875941,12263174,291),'zapdos':(3301,807366,11303124,218),
          'moltres':(3490,855477,11976678,157)}
ZAPDOS_SHA="0c5146dee99e1a9d86c56e4e3b9126a3c5c75b82fe5ebc924be456cee3487845"
SIBLINGS_SHA="526e44589aa5dcd57e1a6c8298f16fb4e11599c556d6bf3efb57ef25c9801f3d"
OLD_COLUMNS={'articuno':360275,'zapdos':359698,'moltres':331396}

def verify_union(parent,zapdos,siblings,mask,out):
    require(digest(parent.read_bytes())==LATE_FRONTS,'exact reviewed parent required')
    require(digest(zapdos.read_bytes())==ZAPDOS_SHA and digest(siblings.read_bytes())==SIBLINGS_SHA,'unreviewed substrate archives')
    reserve=gzip.decompress(mask.read_bytes());ownership,totals=owners(reserve)
    with ZipFile(parent) as old,ZipFile(zapdos) as zap,ZipFile(siblings) as pair:
        old_names=regions(old)
        parent_receipt=old.read('geometry-receipt.json')
        old_counts=json.loads(parent_receipt)['regions']
        manifests=[]
        for archive,schema in ((zap,'origins/zapdos-east-substrate/1'),(pair,'origins/matched-detached-substrates/1')):
            src=json.loads(archive.read('substrate-receipt.json'))
            require(src['schema']==schema and src['parentSha256']==LATE_FRONTS and not src['sampleOnly']
                and src['reserveSha256']==digest(reserve),'wrong review scope')
            require(archive.read('provenance/parent-geometry-receipt.json')==parent_receipt,'parent provenance drift')
            manifests.append(src)
        claims={'zapdos':manifests[0],**manifests[1]['realms']}
        require(set(claims)==set(EXPECTED),'missing all three realms')
        edits={}
        for archive,realms in ((zap,('zapdos',)),(pair,('articuno','moltres'))):
            actual=regions(archive)
            require(old_names.keys()<=actual.keys(),'candidate discarded original region')
            declared={}
            for r in realms:
                for name,v in claims[r]['regions'].items():
                    require(name not in declared,'candidate shares changed region')
                    declared[name]=(r,v)
            require(set(declared)<=set(actual.values()),'claimed region absent')
            for k,name in actual.items():
                if name not in declared:
                    require(k in old_names and archive.read(name)==old.read(old_names[k]),'undeclared region drift')
                    continue
                require(k not in edits,'changed realm region collision')
                r,counts=declared[name]
                edits[k]=(archive,name,r,counts)
        existing=set()
        for (rx,rz),name in old_names.items():
            for i in records(old.read(name)):existing.add((rx*32+i%32,rz*32+i//32))
        actual={r:Counter() for r in EXPECTED};seams={r:set() for r in EXPECTED}
        receipts={}
        with ZipFile(out,'x',ZIP_DEFLATED,compresslevel=6) as dst:
            for rx,rz in sorted(old_names.keys()|edits.keys()):
                key=rx,rz
                name=f'region/r.{rx}.{rz}.mca'
                before_bytes=old.read(old_names[key]) if key in old_names else bytes(8192)
                before=records(before_bytes)
                if key in edits:
                    archive,member,r,target=edits[key]
                    native=archive.read(member)
                    after=records(native)
                    require(all(after.get(i)==b for i,b in before.items()),'old chunk packet was replaced')
                    require(native[4096:8192]==before_bytes[4096:8192],'old timestamp table changed')
                    c=Counter()
                    for i,p in after.items():
                        if i in before:continue
                        cx,cz=rx*32+i%32,rz*32+i//32
                        require((cx,cz) not in existing,'new packet overlaps original')
                        owned=ownership.get((cx,cz),{}).get(r,(0,)*16)
                        vox=parse_chunk(payload(p),cx,cz,persistent_spruce=True,extra_dry={'moss_block'},wetland_plants=True)
                        cols={(x,z) for x,y,z in vox}
                        require(cols and all(owned[z]&(1<<x) for x,z in cols),'outside exact realm polygon')
                        for dx,dz,side in STEPPING:
                            if (cx+dx,cz+dz) not in existing:continue
                            require(all((x>=2 if dx<0 else x<=13) if dx else (z>=2 if dz<0 else z<=13) for x,z in cols),
                                    'new surface changes old dry adjacency')
                            if any((x==(2 if dx<0 else 13)) if dx else (z==(2 if dz<0 else 13)) for x,z in cols):
                                seams[r].add((cx,cz,side,cx+dx,cz+dz))
                        c.update(newChunks=1,newColumns=len(cols),newVoxels=len(vox))
                    require(all(c[k]==target[k] for k in ('newChunks','newColumns','newVoxels')),'per-region census differs')
                    actual[r].update(c)
                    receipts[name]={'chunks':len(after),'dry_blocks':old_counts.get(name,{}).get('dry_blocks',0)+c['newVoxels'],
                                    'sha256':digest(native)}
                else:
                    native=before_bytes
                    receipts[name]=old_counts[name]
                    require(receipts[name]['sha256']==digest(native),'old geometry evidence drift')
                dst.writestr(name_info(name),native,compresslevel=6)
            status={}
            for r,(chunks,columns,voxels,seam_count) in EXPECTED.items():
                require(dict(actual[r])=={'newChunks':chunks,'newColumns':columns,'newVoxels':voxels},'independent census changed')
                require(seams[r]=={tuple(v) for v in claims[r]['detachedSeams']} and len(seams[r])==seam_count,'seam audit differs')
                coverage=OLD_COLUMNS[r]+columns
                status[r]={**dict(actual[r]),'seams':seam_count,'oldColumns':OLD_COLUMNS[r],
                    'coveredReserveColumns':coverage,'unfilledReserveColumns':totals[r]-coverage,
                    'reserveCoverage':round(coverage/totals[r],6)}
            receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':receipts,
                     'terrain_chunks':sum(v['chunks'] for v in receipts.values()),
                     'dry_blocks':sum(v['dry_blocks'] for v in receipts.values())}
            dst.writestr(name_info('geometry-receipt.json'),json.dumps(receipt,sort_keys=True).encode())
            dst.writestr(name_info('README.txt'),b'Detached three-realm dry terrain native codec fixture only. Not a playable save.')
            report={'schema':'origins/three-realm-detached-geometry-audit/1','parent':LATE_FRONTS,'regions':len(receipts),
                'oldPacketsVerified':len(existing),'nativeChunks':receipt['terrain_chunks'],'dryBlocks':receipt['dry_blocks'],
                'realms':status,'newOldRouteEdges':False,'runtimeVerified':False,'visualApproval':False}
    return {**report,'nativeCodecFixtureSha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('parent','zapdos','siblings','mask','out'):p.add_argument(n,type=Path)
    a=p.parse_args()
    print(json.dumps(verify_union(a.parent,a.zapdos,a.siblings,a.mask,a.out),indent=2))
