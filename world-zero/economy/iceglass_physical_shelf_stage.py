"""Exact physically authored qualification + commercial input review; both OFF."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,re
from hashlib import sha256
from iceglass_commercial_miner import GEOMETRY,REGION,SHELF_GEOMETRY,SHELF_REGION,verify_shelf_geometry,need
from iceglass_current_stage import ORIGINAL,META
from iceglass_commercial_workface import compile_pack
from author_current_commercial_shelf import BASE,NAME,decode,ADDITIONS
from galespine_lee_spall import records,payload
QUAL='31b318263c0ddb1193eed41ec6e5e1d982de2ffb39cb948829e1a2a5225f9cb3'
NS='data/origins_private_forge_shelf/function/'
def h(v):return sha256(v).hexdigest()
def flat(raw):
    with ZipFile(BytesIO(raw)) as z:return {n:z.read(n) for n in z.namelist()}
def archive(f,level=6):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(f.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=level)
    return out.getvalue()
def compile_shelf(raw,qual):
    verify_shelf_geometry(raw);need(h(qual)==QUAL,'exact historical shelf qualification source required')
    f=flat(qual);shape=f[NS+'shape.mcfunction'].decode()
    pattern=r'^execute unless loaded (-?\d+ -?\d+ -?\d+) if block (-?\d+ -?\d+ -?\d+) (minecraft:[a-z_]+) run return 0$'
    def split(m):return f'execute unless loaded {m[1]} run return 0\nexecute unless block {m[2]} {m[3]} run return 0'
    shape,n=re.subn(pattern,split,shape,flags=re.M);need(n==11,'unexpected source loaded-floor guards')
    shape=shape.replace('minecraft:blast_furnace','minecraft:smithing_table');f[NS+'shape.mcfunction']=shape.encode()
    # Existing stage authored all seven blocks. No operator materialization or block mutation allowed.
    f[NS+'operator/place.mcfunction']=b'return 0\n'
    m=json.loads(f['origins-forge-shelf-source.json']);m.update(archive=SHELF_GEOMETRY,region=SHELF_REGION,parent=BASE,desk='minecraft:smithing_table',dynamicPlacement=False,selected=False)
    m['proposed_voxels']=[[p,'minecraft:smithing_table' if v=='minecraft:blast_furnace' else v] for p,v in m['proposed_voxels']]
    f['origins-forge-shelf-source.json']=json.dumps(m,sort_keys=True).encode()
    # Authoritative current stage all 44 states, not just inherited conceptual source.
    with ZipFile(BytesIO(raw)) as z:r=records(z.read(NAME))
    cs={};states=[]
    for x,y,z,b in re.findall(r'^execute unless block (-?\d+) (-?\d+) (-?\d+) (minecraft:[a-z_]+) run return 0$',shape,re.M):
        x,y,z=map(int,(x,y,z));cx,cz=x//16,z//16;k=(cx,cz)
        if k not in cs:cs[k]=decode(payload(r[cx%32+32*(cz%32)]),cx,cz,shelf=True)
        actual=cs[k].get((x%16,y,z%16),'minecraft:air');need(actual==b,'current physical shelf guard fails: '+str((x,y,z,b,actual)));states.append([x,y,z,b])
    need(len(states)==44 and all((x,y,z,m) in {tuple(a) for a in states} for (x,y,z),m in ADDITIONS.items()),'incomplete actual shelf shape')
    qualification=archive(f,9)
    c=compile_pack();need(h(c)==ORIGINAL,'original commercial input changed');g=flat(c);meta=json.loads(g[META]);meta.update(archive=SHELF_GEOMETRY,region=SHELF_REGION,predecessorArchive=GEOMETRY,predecessorRegion=REGION,physicalShelfQualification=h(qualification),desk='minecraft:smithing_table',active=False,nativeHostMounted=False,mutationAuthority=False)
    g[META]=json.dumps(meta,sort_keys=True).encode()
    commercial=archive(g)
    # Qualification only non-material sample work; commerce only requests.
    allcmd=b'\n'.join(v for n,v in f.items() if n.endswith('.mcfunction'))
    need(not any(x in allcmd for x in (b' run setblock ',b' run give ',b' run clear ',b'item replace',b'item modify',b'origins_forge_training')),'unexpected qualification mutation')
    return qualification,commercial,dict(schema='origins/physical-commercial-qualification/1',archive=SHELF_GEOMETRY,region=SHELF_REGION,qualification=h(qualification),commercial=h(commercial),exactPhysicalStates=len(states),loadedGuardsCorrected=n,qualificationMutationAuthority=False,commercialMutationAuthority=False,actualLiveIssuer=False,active=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('geometry','source_qual','qualification','commercial','proof'):p.add_argument(k,type=Path)
    a=p.parse_args();q,c,e=compile_shelf(a.geometry.read_bytes(),a.source_qual.read_bytes())
    for p,raw in ((a.qualification,q),(a.commercial,c)):
        with p.open('xb') as f:f.write(raw)
    with a.proof.open('x') as f:json.dump(e,f,sort_keys=True)
    print(json.dumps(e,sort_keys=True))
