"""Exact successor to the 19-member integrated OFF compatibility candidate."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'wildlife'),str(ROOT/'continental')]
import windfold_stormfern_lease as lease
BASE='0724b29129138c3c18de7b5cbb8b8fd9a23e5ec91ca7f76fad0c8fcac44a9f69'
GEOMETRY='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
ALIAS='618fa4f0ad6f0752477deb6c3ce3f633c2123f6a1e69467d781c9779a312d454'
MEMBER='ORIGINS-Canonical-Stormfern-OFF.zip'
def need(ok,why):
    if not ok: raise ValueError(why)
def sha(raw):return sha256(raw).hexdigest()

def current_world_witness(geometry):
    need(sha(geometry.read_bytes())==GEOMETRY,'exact integrated authored geometry required')
    with ZipFile(geometry) as z:
        _,worlds=lease.load((z,),lease.BOX)
        w=worlds[z]
    exact=[]
    for _,code,name,survey_feet,feet,target,support,distance in lease.SITES:
        x,y,z=feet; tx,ty,tz=target
        need(lease.standable(w,feet) and w.get((x,y-1,z))=='minecraft:'+support
             and w.get(target)=='minecraft:fern' and w.get((tx,ty-1,tz))=='minecraft:moss_block'
             and lease.sight(w,feet,target)==distance,'integrated stand/target geometry lost: '+name)
        exact.append({'name':name,'pool':code,'feet':list(feet),'sight':distance})
    return exact

def build(base,terrain,survey,geometry,out):
    need(sha(base)==BASE,'exact predecessor required')
    with ZipFile(BytesIO(base)) as z:
        members=z.namelist()
        need(len(set(members))==len(members),'duplicate review names')
        packs={Path(n).name:z.read(n) for n in members if n.startswith('REVIEW_ONLY/') and n.endswith('.zip')}
    need(len(packs)==19 and sha(packs[MEMBER])==lease.SCOPED,'incorrect stock predecessor')
    witnesses=current_world_witness(geometry)
    variant=lease.bundle(packs[MEMBER],terrain,survey,scoped=True)
    need(sha(variant)==ALIAS,'exact alias build changed')
    originals={k:sha(v) for k,v in sorted(packs.items())}
    packs[MEMBER]=variant
    replacements={k:sha(v) for k,v in sorted(packs.items())}
    need([k for k in originals if replacements[k]!=originals[k]]==[MEMBER],'unintended member replacement')
    # Static set check validates namespaces and intra-set function references. The full
    # official parser additionally needs the historical core and isolated Field Signs fixture.
    code={}
    for name,raw in packs.items():
        with ZipFile(BytesIO(raw)) as z:
            need(len(set(z.namelist()))==len(z.namelist()) and z.testzip() is None,'broken zip')
            for n in z.namelist():
                if n.startswith('data/') and n.endswith('.mcfunction'):
                    need(n not in code,'duplicate native function '+n);code[n]=name
    report={'schema':'origins/integrated-alpha-windfold-review/1','predecessor':BASE,
       'geometry':GEOMETRY,'sharedMember':MEMBER,'oldStock':lease.SCOPED,'newStock':ALIAS,
       'members':replacements,'unchangedMembers':18,'packCount':19,'functionsInAddonPacks':len(code),
       'actualAuthoredGeometry':witnesses,'transferableStockPools':3,'initiallyOff':True,
       'runtimeActivated':False,'nativeHarvestVerified':False,'notAPlayableRelease':True}
    with ZipFile(out,'x') as z:
        def write(name,raw):z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),raw,ZIP_DEFLATED,compresslevel=9)
        for name,raw in sorted(packs.items()):write('REVIEW_ONLY/'+name,raw)
        write('Compatibility-Proof.json',json.dumps(report,indent=2,sort_keys=True).encode()+b'\n')
        write('README.txt',b'OFF compatibility review only. No install, reward grant, live harvesting or runtime.\n')
    return {'archive':sha(out.read_bytes()),**report}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','terrain','survey','geometry','out'):p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.base.read_bytes(),a.terrain,a.survey.read_bytes(),a.geometry,a.out),indent=2,sort_keys=True))
