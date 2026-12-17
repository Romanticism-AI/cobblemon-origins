"""Prove why the approved hosted and local test worlds legitimately differ."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
from zlib import decompress

from reviewed_rehearsal import classify
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'platform'),str(ROOT/'moltres')]
from clinker_lee import BENCHMARKS, WEIR
from offline_anvil import parse_chunk

WORLD='ORIGINS-Private-Rehearsal'
REGION=WORLD+'/region/r.-3.4.mca'
METADATA={'Region-Preview-Verification.json','Trial-Verification.json','World-Region-SHA256.json'}


def chunks(data):
    for i in range(1024):
        offset=int.from_bytes(data[4*i:4*i+3],'big')*4096
        if not offset:
            continue
        length=int.from_bytes(data[offset:offset+4],'big')
        if length<2 or length>4096*data[4*i+3]-4 or data[offset+4]!=2:
            raise ValueError('Unexpected Anvil sector or compression')
        cx,cz=-96+i%32,128+i//32
        yield (cx,cz),decompress(data[offset+5:offset+4+length])


def changed_cells(old,new):
    if old[:8192]!=new[:8192]:
        raise ValueError('Region footprint or header changed')
    left,right=dict(chunks(old)),dict(chunks(new))
    changes={}
    amended=[]
    original={}
    for (cx,cz),raw in left.items():
        new=right[(cx,cz)]
        if raw==new:
            continue
        amended.append((cx,cz))
        before=parse_chunk(raw,cx,cz)
        after=parse_chunk(new,cx,cz)
        for x,y,z in set(before)|set(after):
            point=x,y,z
            a,b=before.get(point,'minecraft:air'),after.get(point,'minecraft:air')
            if a!=b:
                if a!='minecraft:air':
                    raise ValueError('Reviewed Clinker changes must retain all pre-existing blocks')
                changes[(cx*16+x,y,cz*16+z)]=b
        for (x,y,z),block in before.items():
            original[cx*16+x,y,cz*16+z]=block
    return changes,amended,original


def expected_clinker_additions(original):
    markers={point:('blackstone','polished_tuff','calcite','calcite','copper_block')
             for left,right,_ in BENCHMARKS.values() for point in (left,right)}
    markers.update({(x,z):('blackstone','obsidian','calcite')[:height] for x,z,height in WEIR})
    out={}
    for (x,z),materials in markers.items():
        top=max(y for a,y,b in original if a==x and b==z)
        out.update({(x,top+i,z):'minecraft:'+material for i,material in enumerate(materials,1)})
    return out


def audit(local,hosted):
    a,b=classify(local),classify(hosted)
    if (a['reviewed'],b['reviewed'])!=('local-five-roles','github-five-roles-clinker'):
        raise ValueError('Only the two reviewed immutable archives can be compared here')
    with ZipFile(local) as x, ZipFile(hosted) as y:
        names=set(x.namelist())
        if names!=set(y.namelist()) or len(names)!=len(x.namelist()) or len(names)!=len(y.namelist()):
            raise ValueError('Installed rehearsal members differ')
        changed={path for path in names if x.read(path)!=y.read(path)}
        if changed!=METADATA|{REGION}:
            raise ValueError('Unexpected change outside the exact Clinker region and build receipts')
        delta,touched,original=changed_cells(x.read(REGION),y.read(REGION))
        expected=expected_clinker_additions(original)
        if delta!=expected or len(delta)!=42:
            raise ValueError('Do not normalize away unreviewed terrain changes')
        newregion=sha256(y.read(REGION)).hexdigest()
    return {'schema':'origins/reviewed-clinker-rehearsal-delta/1',
            'local_archive_sha256':a['archive_sha256'],'hosted_archive_sha256':b['archive_sha256'],
            'same_world_member_count':len(names),'region_bytes_changed':[REGION],
            'changed_chunk_count':len(touched),'regular_datapacks_and_level_unchanged':True,
            'added_authored_blocks':len(delta),'changed_existing_blocks':0,
            'changed_hosted_region_sha256':newregion,'puzzle_playtests_verified_here':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('local',type=Path)
    p.add_argument('hosted',type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.local,a.hosted),indent=2))
