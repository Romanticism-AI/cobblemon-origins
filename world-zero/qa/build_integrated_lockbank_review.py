"""Rebuild the OFF V4 successor: exact Lockbank issuer, foundation and paid Cook."""
from argparse import ArgumentParser
from io import BytesIO
from hashlib import sha256
from pathlib import Path
import json
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','platform')]
import sparse_harvest_runtime as harvest
import zapdos_blacksmith_foundation as training
from compare_landscape_routes import distances,feet_masks,PASSABLE,REGION,OFF
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk

V4='39455c6224c05c6b2dc090a2e1a25d24c71b9bd3e99250ec113134af98f02833'
GEOMETRY='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
WORKSHOPS='ORIGINS-Canonical-Workshops-OFF.zip'
COOK='Shore-Field-Cook-Scoped-XP-OFF.zip'
COOK_PIN='32691aaf8a1731f8586b18b3f62fb9a3b1f00b4adbe5b0ba26d49d49888eb519'
ISSUER='ORIGINS-Lockbank-Clay-Shared-OFF.zip'
FOUNDATION='d8c98902344fc6d11c5e9559dbb68693d01e659fe7cdd952381f9e5aa0ada2f5'
P='data/origins_sparse_harvest/function/'
HOME=(672,79,290)
Sluice=(1534,69,672)
WINDOW=(600,1599,170,729)
BOOT_TAG='owxg.lockbank'
LOCAL=harvest.NODE.replace('tag=owxg.node',f'tag={BOOT_TAG}')
CENTER='positioned 1398.13 67 318.5'
EXACT=f'@e[type=minecraft:interaction,tag={BOOT_TAG},distance=..0.04]'
TALLY='owxg_exact'
BLOCK='origins-shore-cook-profession-xp.json'
COOK_META='origins-shore-cook-paid-delivery.json'


def need(ok,why):
    if not ok:raise ValueError(why)


def sha(raw):return sha256(raw).hexdigest()


def js(v):return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()


def unpack(raw):
    with ZipFile(BytesIO(raw)) as z:
        names=z.namelist()
        need(len(names)==len(set(names)) and z.testzip() is None,'invalid predecessor ZIP')
        return {k:z.read(k) for k in names}


def bundle(files):
    b=BytesIO()
    with ZipFile(b,'w') as z:
        for k,v in sorted(files.items()):
            z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return b.getvalue()


def geometry(path,row):
    need(sha(path.read_bytes())==GEOMETRY,'requires exact V4 authored terrain')
    x0,x1,z0,z1=WINDOW
    selected={tuple(row['host']):row['host_block'],
              tuple(row['stand_feet']):'minecraft:air',
              (1398,66,318):row['standing_support'],
              (1398,68,318):'minecraft:air',
              (1397,67,318):'minecraft:air'}
    checks={p:'minecraft:air' for p in selected}
    blocks={}
    columns=0
    with ZipFile(path) as z:
        for n in z.namelist():
            mt=REGION.fullmatch(n)
            if not mt:continue
            rx,rz=map(int,mt.groups())
            if not (x0//512<=rx<=x1//512 and z0//512<=rz<=z1//512):continue
            for slot,packet in records(z.read(n)).items():
                cx,cz=rx*32+slot%32,rz*32+slot//32
                if not (x0//16<=cx<=x1//16 and z0//16<=cz<=z1//16):continue
                for (x,y,zz),value in parse_chunk(payload(packet),cx,cz,
                        persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'}).items():
                    x+=cx*16;zz+=cz*16
                    if not (x0<=x<=x1 and z0<=zz<=z1):continue
                    if (x,y,zz) in checks:checks[x,y,zz]=value
                    if value not in PASSABLE:blocks[x,zz]=blocks.get((x,zz),0)|(1<<(y+OFF))
    need(checks==selected,'historic Lockbank block, support or required headroom differs')
    feet=feet_masks(blocks);columns=len(blocks)
    stand=tuple(row['stand_feet']);entry=tuple(row['entry'])
    home,_=distances(blocks,feet,HOME,{stand,entry,Sluice})
    gate,_=distances(blocks,feet,Sluice,{stand})
    seam,_=distances(blocks,feet,entry,{stand})
    need(seam[stand]<=row['audited_dry_steps'],'lost historic signed seam connection')
    return {'workshopFeet':HOME,'lockbankFeet':stand,'level3ReedglassFeet':Sluice,
            'dryEdgesWorkshopToClay':home[stand],'dryEdgesWorkshopToReedglass':home[Sluice],
            'dryEdgesReedglassToClay':gate[stand],'dryEdgesSeamEntryToClay':seam[stand],
            'searchBounds':WINDOW,'drySupportColumns':columns,'physicalAccessOnly':True}


def issuer(row):
    need(row['job_id']=='lockbank_seam' and row['realm']=='zapdos' and row['stand_feet']==[1398,67,318],
         'unreviewed ore domain')
    f=harvest.build([row])
    t=f['tick'].splitlines()
    index=next(i for i,s in enumerate(t) if 'run function origins_sparse_harvest:node/zapdos' in s)
    need(t[index].count('as @e[type=minecraft:interaction,tag=owxg.r2] at @s')==1
         and 'positioned 1398.13 67 318.5' in t[index-1],
         'issuer node execution anchor changed')
    t[index:index+1]=[
      f'scoreboard players set #lockbank {TALLY} 0',
      f'execute in minecraft:overworld {CENTER} as {EXACT} run scoreboard players add #lockbank {TALLY} 1',
      t[index].replace('as @e[type=minecraft:interaction,tag=owxg.r2] at @s',
           f'if score #lockbank {TALLY} matches 1 {CENTER} as {EXACT} at @s'),
    ]
    t[-1]=f'execute in minecraft:overworld {CENTER} as {EXACT} if data entity @s attack run data remove entity @s attack'
    f['tick']='\n'.join(t)+'\n'
    f['load']+=f'scoreboard objectives add {TALLY} dummy\n'
    f['install/zapdos']=f['install/zapdos'].replace('"owxg.r2"',f'"{BOOT_TAG}"').replace(harvest.NODE,EXACT)
    # Restrict score mutations and receipt to one exact installed node, including
    # when @s is the player and differs from the marker by ~0.37 horizontal blocks.
    for k in ('hit/zapdos','pay/zapdos'):
        f[k]=f[k].replace(harvest.NODE,LOCAL)
        f[k]=(f'execute unless score #lockbank {TALLY} matches 1 run return 0\n'+f[k])
    f['node/zapdos']=f['node/zapdos'].replace('gamemode=adventure,x=',
          'gamemode=adventure,nbt={OnGround:1b,DeathTime:0s},x=').replace(
          ' if items entity @s weapon.mainhand ', ' unless entity @s[nbt={Health:0.0f}] if items entity @s weapon.mainhand ')
    # The historical core has no such stage score; it remains externally supplied.
    # Never mount the old all-seams issuer together with this alternative.
    out={'pack.mcmeta':js({'pack':{'pack_format':48,'description':'Lockbank shared clay only | OFF'}})}
    for key in ('load','tick'):
        out[f'data/minecraft/tags/function/{key}.json']=js({'values':['origins_sparse_harvest:'+key]})
    out.update({P+k+'.mcfunction':v.encode() for k,v in f.items()})
    out['origins-lockbank-shared-issuer.json']=js(dict(
        schema='origins/lockbank-shared-issuer/1',source=row,nodes=1,leaseTicks=100,regenTicks=650,
        nativeProgressionLevel=3,requiresExternalJobStage2=True,requiresExternalMinerAuthority=True,
        requiresNativeIssuedTaggedPick=True,grantsTool=False,grantsQualification=False,
        mountsTerrain=False,nativePlayed=False,active=False))
    return bundle(out)


def bind_cook(raw,workshop):
    need(sha(raw)==COOK_PIN and sha(workshop)==FOUNDATION,'exact paid Cook and training Workshop required')
    pack=unpack(raw)
    md=json.loads(pack[BLOCK]); paid=json.loads(pack[COOK_META])
    need(md['workshopCraftXpSha256']==training.PIN and paid['workshopPeer']==training.PIN
         and md['active'] is False and paid['active'] is False,'Cook prior witness changed')
    md['workshopCraftXpSha256']=FOUNDATION
    paid['workshopPeer']=FOUNDATION
    pack[BLOCK]=js(md);pack[COOK_META]=js(paid)
    return bundle(pack)


def build(v4,terrain,proof_folder,graph):
    need(sha(v4)==V4,'exact V4 predecessor required')
    members={Path(k).name:v for k,v in unpack(v4).items() if k.startswith('REVIEW_ONLY/') and k.endswith('.zip')}
    need(len(members)==19 and ISSUER not in members,'expected the original 19-pack V4 set')
    row=next(r for r in harvest.audited(proof_folder) if r['realm']=='zapdos')
    distances_report=geometry(terrain,row)
    old={name:sha(raw) for name,raw in members.items()}
    ws=training.bundle(members[WORKSHOPS],graph)
    new_cook=bind_cook(members[COOK],ws)
    members[WORKSHOPS]=ws; members[COOK]=new_cook
    members[ISSUER]=issuer(row)
    new={name:sha(raw) for name,raw in members.items()}
    need({x for x in old if new[x]!=old[x]}=={WORKSHOPS,COOK},'unapproved replacement')
    functions=set()
    for content in members.values():
        code={n for n in unpack(content) if n.startswith('data/') and n.endswith('.mcfunction')}
        need(functions.isdisjoint(code),'duplicate function authority')
        functions|=code
    report=dict(schema='origins/integrated-lockbank-review/1',predecessor=V4,geometry=GEOMETRY,
        members=new,unchangedMembers=17,active=False,nativePlayed=False,crashAtomic=False,
        externalStageAndMiningAuthorityStillRequired=True,packCount=len(members),functions=len(functions),
        **distances_report)
    files={'REVIEW_ONLY/'+k:v for k,v in members.items()}
    files['Compatibility-Proof.json']=js(report)
    files['README.txt']=b'OFF checksum and command review only. Do not install. No terrain installer or authority issuer.\n'
    return bundle(files), report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('v4','geometry','proof-folder','graph','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    raw,report=build(a.v4.read_bytes(),a.geometry,a.proof_folder,a.graph.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(json.dumps(dict(report,archive=sha(raw)),sort_keys=True))
