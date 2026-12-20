"""Compile a single OFF compatibility pack set from exact independently tested components."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,sys

ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'combat'),str(ROOT/'continental'),str(ROOT/'qa')]
import guardian_starter_candidate as guardian
import crafting_profession_levels as craft
import gathering_profession_levels as gather
import shore_cook_profession_xp as cook

STANDARD='c3980ea5c25865dd9b3d270bcc2e180c6618a7a5ce9629038165f88af582d275'
SCOPED='0a0417bac64852fbcbcfb25623eb61a0de7d89d693ba290eb01463c6bb7b3c30'
FIELD='df6859b9d88e75360cfd8a4d0955bc2911fa4ad9778bfe2cc42c9892be72ba25'
CLASS='ORIGINS-Canonical-Class-OFF.zip'
WORKSHOP='ORIGINS-Canonical-Workshops-OFF.zip'
COOK='Shore-Field-Cook-Scoped-XP-OFF.zip'
EXPECTED={CLASS:'561fc42ba3823d90b1029bff2954bd6a7d405e3344a1289e159bbccd8e5e6f14',
          WORKSHOP:'a239db367481d20db7503e5f23543c795121be76e45bde2ca44ea7fd46b0f277',
          COOK:'a9364af724896cd06fd17014bc50ac474d91eda48af79ba64b941599361b6e70',
          'ORIGINS-Canonical-Frostpine-OFF.zip':'9922e003d5a847130ab04adfdee10a37fb37e7b8f3b733f7ec709bc24a0efd76',
          'ORIGINS-Canonical-Stormfern-OFF.zip':'9bd6dba475e42aac94e4bddfd96e328424a8c9d81f5e234923201d71bbaa898e',
          'ORIGINS-Canonical-Blackglass-Copper-OFF.zip':'24b05644caff36b1b63fe0e12a32f6ffa5c3bb887f541e2eeb89d653238c2a92'}

def digest(raw):return sha256(raw).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)

def build(standard,scoped,shore):
    need(digest(standard)==STANDARD and digest(scoped)==SCOPED and digest(shore)==FIELD,
          'Exact standard, scoped, and historical field inputs required')
    with ZipFile(BytesIO(scoped)) as z:
        names=z.namelist()
        need(len(names)==len(set(names)),'Duplicate runtime members')
        packs={Path(n).name:z.read(n) for n in names if n.startswith('datapacks/') and n.endswith('.zip')}
    need(len(packs)==18 and CLASS in packs and WORKSHOP in packs,'Wrong current pack inventory')
    need(digest(packs[CLASS])==guardian.CLASS,'Scoped class base differs from reviewed standard')
    replaced={CLASS:guardian.pack(standard),WORKSHOP:craft.build(packs[WORKSHOP],True)}
    for lane in gather.LANES:replaced[lane.filename]=gather.replace(packs[lane.filename],lane,True)
    replaced[COOK]=cook.bundle(shore,replaced[WORKSHOP])
    need({k:digest(v) for k,v in replaced.items()}==EXPECTED,'Exact combined source output changed')
    original={k:digest(v) for k,v in packs.items()}
    packs.update(replaced)
    need(len(packs)==19,'Scope inventory changed')
    funcs={}
    for pack_name,raw in sorted(packs.items()):
        with ZipFile(BytesIO(raw)) as z:
            entries=z.namelist();need(len(entries)==len(set(entries)) and 'pack.mcmeta' in entries,'Invalid pack')
            for name in entries:
                if name.startswith('data/') and name.endswith('.mcfunction'):
                    need(name not in funcs,'Duplicate function namespace: '+name)
                    funcs[name]=pack_name
    return packs,{'schema':'origins/integrated-alpha-candidate-compatibility/1','standard':STANDARD,'scoped':SCOPED,
        'shore':FIELD,'packCount':len(packs),'exactPacks':{k:digest(v) for k,v in sorted(packs.items())},
        'replacementPacks':{k:{'original':original.get(k),'replacement':digest(v)} for k,v in replaced.items()},
        'newOptionalGatesDefaultOff':True,'nativeRuntimeActivated':False,'authenticatedCombatVerified':False,
        'nativeProfessionXpVerified':False,'includesOnlyDataPackCompatibilityCandidate':True,
        'notAPlayableRelease':True,'functionsInAddonPacks':len(funcs)}

def bundle(standard,scoped,shore,out):
    packs,report=build(standard,scoped,shore)
    with ZipFile(out,'x') as z:
        def write(name,raw):z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),raw,ZIP_DEFLATED,compresslevel=9)
        for name,data in sorted(packs.items()):write('REVIEW_ONLY/'+name,data)
        write('Compatibility-Proof.json',json.dumps(report,sort_keys=True,indent=2).encode()+b'\n')
        write('README.txt',b'OFF private compatibility review. Not a runtime, save, release, resource pack or install bundle. No authentication or live gameplay.\n')
    return digest(out.read_bytes()),report

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('standard','scoped','shore','out'):p.add_argument(n,type=Path)
    a=p.parse_args();pin,report=bundle(a.standard.read_bytes(),a.scoped.read_bytes(),a.shore.read_bytes(),a.out)
    print(json.dumps({'archive':pin,**report},indent=2))
