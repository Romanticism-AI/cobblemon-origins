"""Compose only original reviewed Rimefold and Splitreed, with no runtime artifact."""
import argparse
from pathlib import Path
import sys
from zipfile import ZipFile
import json

QA=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(QA))
from build_private_reviewed_six import dump, records, coords, decode, sha
from galespine_lee_spall import payload
from offline_anvil import parse_chunk, SECTOR
from build_exploration_save import zip_item
from verify_anvil_with_minecraft import audit
from stage_splitreed_native import OVERLAY as SPLIT_ARCHIVE, PROOF as SPLIT_PROOF, REGION as SPLIT_REGION, NEW_REGION as SPLIT_NEW, BASE_REGION as SPLIT_OLD
from rimefold_basin import REGION as RIME_REGION, SOURCE as RIME_OLD

GEOMETRY='c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
RIME_ARCHIVE='9c0edd0cc75534ac9d37682d8f50d740fb839939706a4e647f2f8fcf57800c8f'
RIME_NEW='52f56e73a590b748e47e6d2ffea0ecf75d06aa603566d828cce7184efda616be'
RIME_PROOF='be081fe4d54236729554669a0eebd5b46beced570c6e2ec2e4a2aa1cb357753c'
PINS={
    RIME_REGION:(RIME_ARCHIVE,RIME_OLD,RIME_NEW,RIME_PROOF,'Rimefold-Basin-Proof.json',11048,46869,58),
    SPLIT_REGION:(SPLIT_ARCHIVE,SPLIT_OLD,SPLIT_NEW,SPLIT_PROOF,'Splitreed-Backwater-Proof.json',9636,57851,52),
}
NATIVE_PROOFS={
    RIME_REGION:'885eb73db08b801e8c49bd288368848996e13039ff4b8bfe7fc4b3b25c8acc06',
    SPLIT_REGION:'ae953ddba9b4e3faa1a0fd2fd08a3f78b0d9aa1c1c663ba5dbb08b5f293fac44',
}

def need(ok,msg):
    if not ok: raise ValueError(msg)

def differential(name,prev,new,expected=None):
    a,b=records(prev),records(new); rx,rz=coords(name)
    need(a.keys()<=b.keys() and prev[SECTOR:2*SECTOR]==new[SECTOR:2*SECTOR],'old chunk or timestamp lost')
    changed=[];cols=adds=0
    for i,data in b.items():
        if a.get(i)==data:continue
        cx,cz=32*rx+i%32,32*rz+i//32
        before=decode(a[i],cx,cz,name) if i in a else {}
        after=parse_chunk(payload(data),cx,cz,persistent_spruce=True)
        need(all(after.get(k)==v for k,v in before.items()),'old voxel overwritten')
        new_vox=after.keys()-before.keys()
        old_columns={(x,z) for x,y,z in before}
        new_columns={(x,z) for x,y,z in new_vox}
        need(not old_columns&new_columns,'occupied column footprint overwritten')
        cols+=len(new_columns);adds+=len(new_vox)
        changed.append((cx,cz))
    need((cols,adds,len(changed))==(PINS[name][5:] if expected is None else expected),'native addition count drift')
    return dict(new_columns=cols,added_blocks=adds,dirty_chunks=changed,added_chunks=len(b)-len(a),
                preserved_literal_packets=len(b)-len(changed),occupied_columns_changed=0)

def compose(geometry,rimefold,splitreed,java,server_jar,out_geometry,out_overlay,out_receipt):
    need(sha(geometry.read_bytes())==GEOMETRY,'not original exact six geometry')
    replacements={}
    with ZipFile(geometry) as z:
        meta=json.loads(z.read('geometry-receipt.json'))
        need(len(meta['regions'])==42,'wrong region inventory')
        evidence={}
        for name,path in ((RIME_REGION,rimefold),(SPLIT_REGION,splitreed)):
            package,a,b,pin,label,*_=PINS[name]
            need(sha(path.read_bytes())==package,'unreviewed optional package: '+name)
            with ZipFile(path) as q:
                need(set(q.namelist())=={name,label},'wrong optional archive members')
                old=z.read(name);new=q.read(name);proof=q.read(label)
                need((sha(old),sha(new),sha(proof))==(a,b,pin),'wrong pinned native lineage')
                replacements[name]=new
                d=differential(name,old,new)
                meta['regions'][name].update(sha256=b,chunks=meta['regions'][name]['chunks']+d['added_chunks'],
                     dry_blocks=meta['regions'][name]['dry_blocks']+d['added_blocks'])
                for target,src in [('terrain_chunks','added_chunks'),('dry_blocks','added_blocks'),('dry_columns','new_columns')]:
                    meta[target]+=d[src]
                evidence[name]=dict(**d,oldRegionSha256=a,newRegionSha256=b,
                                    isolatedNativeReceipt=NATIVE_PROOFS[name],isolatedProof=pin,isolatedOverlay=package)
        with ZipFile(out_geometry,'x') as out:
            for name in sorted(meta['regions']):
                data=replacements[name] if name in replacements else z.read(name)
                need(sha(data)==meta['regions'][name]['sha256'],'noncandidate region drift')
                zip_item(out,name,data)
            zip_item(out,'geometry-receipt.json',dump(meta))
            zip_item(out,'README.txt',b'Private combined Rimefold and Splitreed terrain only. No launcher or runtime.\n')
    audit(out_geometry,java,server_jar)
    receipt=dump(dict(schema='origins/private-rimefold-splitreed-terrain/1',sourceGeometry=GEOMETRY,
        geometry=sha(out_geometry.read_bytes()),officialOfflineAnvil=True,regionCount=42,replaced=evidence,
        addedDefaultLaunchPermission=False,optionalPacksLoaded=False,serverStarted=False))
    with ZipFile(out_overlay,'x') as out:
        for name,data in sorted(replacements.items()):zip_item(out,name,data)
        zip_item(out,'Rimefold-Splitreed-Proof.json',receipt)
    with out_receipt.open('xb') as f:f.write(receipt)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('geometry','rimefold','splitreed','server-jar','out-geometry','out-overlay','out-receipt'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--java',required=True)
    compose(**vars(p.parse_args()))
