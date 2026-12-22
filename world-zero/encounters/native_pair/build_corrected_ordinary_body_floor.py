"""Native exact body/floor witness for the finalized 40 static Woodland rows."""
import json,math
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from zipfile import ZipFile
from verify_selected_dungeon_descendant_geometry import geom
POLICY='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74'
ARCHIVE='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
def h(x):return sha256(x).hexdigest()
def build(archive,policy):
    assert h(archive.read_bytes())==ARCHIVE and h(policy.read_bytes())==POLICY
    p=json.loads(policy.read_bytes());assert p['nativeActiveBeds']==0 and p['staticGroundCandidates']==40 and p['heldBeds']==32 and p['ratesApproved'] is False
    rows=[]
    with ZipFile(archive) as z:
        get,_,_=geom(z)
        for s in p['rows']:
            if s['disposition']!='STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE':continue
            x,y,z0=s['bed'];w=s['conservativeWidth'];ht=s['conservativeHeight'];eps=1e-7
            assert h(z.read(s['nativeRegion']))==s['regionSha']
            xs=range(math.floor(x+.5-w/2+eps),math.floor(x+.5+w/2-eps)+1);zs=range(math.floor(z0+.5-w/2+eps),math.floor(z0+.5+w/2-eps)+1)
            floor=[];air=[]
            for xx in xs:
                for zz in zs:
                    f=get((xx,y-1,zz));assert f.get('Properties') is None and f['Name'] in {'minecraft:clay','minecraft:andesite','minecraft:blackstone','minecraft:moss_block','minecraft:snow_block','minecraft:packed_ice','minecraft:smooth_basalt','minecraft:tuff','minecraft:terracotta','minecraft:calcite','minecraft:basalt'}
                    floor.append([xx,y-1,zz,f['Name']])
                    for yy in range(y,math.floor(y+ht-eps)+1):
                        assert get((xx,yy,zz))=={'Name':'minecraft:air'};air.append([xx,yy,zz,'minecraft:air'])
            rows.append(dict(slot=s['slot'],floor=floor,air=air))
    assert len(rows)==40
    return dict(schema='origins/corrected-woodland-ordinary-native-body-floor/1',archive=ARCHIVE,policy=POLICY,rows=rows,nativeActivation=False,ratesApproved=False)
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--policy',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    result=build(a.archive,a.policy);raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();a.out.write_bytes(raw);print(h(raw),sum(len(r['floor'])+len(r['air']) for r in result['rows']))
