"""Pure offline V5 successor: replace only the reviewed room authority peer."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

from check_pack_set import inspect

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'encounters'/'starter'))
from build_starter import NS,STAGES,STATION_RADIUS,build,load_manifest

BASE='4aff1554904433d7bb12aed3d4745b75c8158ce0982617048a35f1eb470653e6'
CORE='53d5c67a42b0f5bb7178b3a43f6c917e099f108d49a041cb49551e497260174f'
MANIFEST='8248567b5f18330f741b940238ed431077861e26b2ce8b4c31de552d077dcb56'
OLD_ROOM='87bbe0daa3cd2e8445a47d47755813440a86a62f6c79ecd9c0eb2957f4716b1f'
ROOM='ORIGINS-Canonical-Room-Authority-OFF.zip'
PREFIX='REVIEW_ONLY/'


def sha(raw):return sha256(raw).hexdigest()


def need(ok,reason):
    if not ok:raise ValueError(reason)


def members(raw):
    with ZipFile(BytesIO(raw)) as z:
        names=z.namelist()
        need(len(names)==len(set(names)) and z.testzip() is None,'Malformed input pack')
        return {n:z.read(n) for n in names}


def bundle(files):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for n,v in sorted(files.items()):
            z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


def integrate(base,manifest,core):
    need(sha(base)==BASE,'Expected exact reviewed Lockbank V5 archive')
    need(sha(manifest.read_bytes())==MANIFEST and sha(core.read_bytes())==CORE,
         'Expected exact canonical room manifest and command parser core')
    old=members(base)
    evidence=json.loads(old['Compatibility-Proof.json'])
    packs={k[len(PREFIX):]:v for k,v in old.items() if k.startswith(PREFIX) and k.endswith('.zip')}
    pins={k:sha(v) for k,v in packs.items()}
    need(set(old)=={PREFIX+k for k in pins}|{'Compatibility-Proof.json','README.txt'} and
         len(pins)==20 and pins==evidence['members'] and pins.get(ROOM)==OLD_ROOM and
         evidence['active'] is evidence['nativePlayed'] is False,
         'V5 reviewed room or unchanged peer pack pins differ')
    canon=load_manifest(manifest)
    with TemporaryDirectory() as d:
        tmp=Path(d);generated=tmp/'room'
        # This immutable review changes exactly 36 pair station functions;
        # later admission/current-level policy belongs to the fresh build.
        build(generated,canon,verified=True,hooks=True,archive_earned_level=True)
        new={p.relative_to(generated).as_posix():p.read_bytes() for p in generated.rglob('*') if p.is_file()}
        earlier=members(packs[ROOM])
        need(new.keys()==earlier.keys(),'Room pack member set changed')
        changed=set()
        for site,room in canon.items():
            for phase in STAGES:
                x,y,z=room['anchors'][phase]
                n=f'data/{NS}/function/pair/{site}/{phase}.mcfunction'
                clause=f' positioned {x+.5} {y} {z+.5} if entity @s[distance=..{STATION_RADIUS}]'.encode()
                need(new[n].count(clause)==1 and new[n].replace(clause,b'',1)==earlier[n],
                     'Unexpected changes to physical co-witness entrypoint '+n)
                changed.add(n)
        need(len(changed)==36 and changed=={k for k in new if new[k]!=earlier[k]},
             'Unexpected room-authority member change')
        packs[ROOM]=bundle(new)
        after={k:sha(v) for k,v in packs.items()}
        need({k for k in after if after[k]!=pins[k]}=={ROOM},'Unrelated V5 pack replacement')
        addon=[]
        for n,data in sorted(packs.items()):
            q=tmp/n;q.write_bytes(data);addon.append(q)
        f,t,r=inspect([core,*addon])
    report={**evidence,'schema':'origins/integrated-lockbank-paired-stations-review/1','predecessor':BASE,
            'members':after,'unchangedMembers':19,'changedPack':ROOM,'oldRoomAuthority':OLD_ROOM,
            'changedPairFunctions':36,'coreCommandReference':CORE,'manifest':MANIFEST,
            'staticCommands':{'functions':f,'functionTags':t,'references':r},
            'notAPlayableRelease':True,'nativePlayed':False}
    product={PREFIX+k:v for k,v in packs.items()}
    product['Compatibility-Proof.json']=json.dumps(report,sort_keys=True,indent=2).encode()+b'\n'
    product['README.txt']=b'OFF private checksum and command review only. Do not install. No terrain or new authority.\n'
    return bundle(product),report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','manifest','core','out'):p.add_argument(n,type=Path)
    a=p.parse_args()
    raw,report=integrate(a.base.read_bytes(),a.manifest,a.core)
    with a.out.open('xb') as f:f.write(raw)
    print(json.dumps({'archive':sha(raw),**report},sort_keys=True))
