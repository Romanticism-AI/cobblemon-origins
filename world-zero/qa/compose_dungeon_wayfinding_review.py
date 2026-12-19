"""Compose the two physical dungeon cues into one OFF terrain review, not a save."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import sys

WORLD=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORLD))
from audit_solo_entrance_geometry import audit as entrance_audit
from articuno import whiteout_threshold_masonry as whiteout
from zapdos import thunderhead_return_cairn as thunderhead
from offline_anvil import zip_item
from verify_anvil_with_minecraft import audit

DUNGEONS=(whiteout,thunderhead)


def merge(parts):
    regions={}
    chunks=blocks=0
    for name,native,info in parts:
        if name in regions or set(info['regions'])!={name}:
            raise ValueError('terrain patches must own separate exact regions')
        entry=info['regions'][name]
        if entry['sha256']!=sha256(native).hexdigest():
            raise ValueError('terrain bytes do not match the region receipt')
        regions[name]=entry
        chunks+=entry['chunks']
        blocks+=entry['dry_blocks']
    if len(regions)!=2:
        raise ValueError('expected both independent dungeon patches')
    return {'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':regions,
            'terrain_chunks':chunks,'dry_blocks':blocks}


def review(host,out,report,jar,java):
    if out.exists() or report.exists() or out.is_symlink() or report.is_symlink():
        raise ValueError('choose new output paths')
    parts=[]
    proof={}
    for label,module in zip(('Whiteout Roost','Thunderhead Array'),DUNGEONS,strict=True):
        region,receipt,finding=module.compose(host)
        parts.append((module.REGION,region,receipt))
        proof[label]={'region':module.REGION,'geometry':finding['schema']}
    merged=merge(parts)
    adjusted={name:region for name,region,_ in parts}
    baseline=entrance_audit(host)
    review=entrance_audit(host,terrain_overlays=adjusted)
    if baseline['matching_sites']!=9 or baseline['sites']!=review['sites']:
        raise ValueError('the combined cues changed at least one archived entry predicate')
    def dump(data):return (json.dumps(data,indent=2,sort_keys=True)+'\n').encode()
    with TemporaryDirectory(dir=out.parent) as tmp:
        candidate=Path(tmp)/out.name
        with ZipFile(candidate,'x') as z:
            for name in sorted(adjusted):
                zip_item(z,name,adjusted[name])
            zip_item(z,'geometry-receipt.json',dump(merged))
            zip_item(z,'README.txt',b'Optional two-region offline review only. Not a save or an installer. Do not mount on a live server.\n')
        audit(candidate,java,jar)
        evidence={'schema':'origins/dungeon-wayfinding-pair/1',
                  'exact_host_sha256':baseline['archive_sha256'],'candidate_sha256':sha256(candidate.read_bytes()).hexdigest(),
                  'patched_regions':proof,'mojang_region_read_passed':True,'regions':merged['regions'],
                  'local_block_changes':len(whiteout.FACES)+sum(len(v[2]) for v in thunderhead.STACKS.values()),
                  'unchanged_dungeon_gate_blocks':sum(len(r['blocks']) for r in review['sites']),
                  'client_launched':False,'server_launched':False,'mounted':False}
        with out.open('xb') as f:f.write(candidate.read_bytes())
        with report.open('xb') as f:f.write(dump(evidence))
    return evidence


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for flag in ('host','out','report','server-jar'):
        p.add_argument('--'+flag,type=Path,required=True)
    p.add_argument('--java',default='java')
    args=p.parse_args()
    print(json.dumps(review(args.host,args.out,args.report,args.server_jar,args.java)))
