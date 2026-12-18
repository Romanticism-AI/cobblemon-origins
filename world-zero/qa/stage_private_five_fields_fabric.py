"""Stage and compare the exact five-field Fabric/Cobblemon fixture without launching."""
import argparse
from functools import lru_cache
import gzip
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'platform'),str(HERE/'gameplay')]
from save_evidence import NBT
from build_private_reviewed_six import decode, records, sha, dump
from galespine_lee_spall import payload, chunk_key
from offline_anvil import parse_chunk
from run_reedglass_headless import extract
from run_alpha_onboarding_headless import stage_exact_cache, properties, CACHE

WORLD='ORIGINS-Private-Rehearsal'
SOURCE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
BASE='c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
GEO='1eaebc3c238e064db1cee5b144cae3f0418af24d15415518d0c913c106e8cea3'
PROOF='5a08e511c1eefb03eac6ee142187c603b531fd622487f1bff4307d51d29a3ae1'
PARENT='bd5205afe7ff087a30bc20f289b919515d3295f9dfc63dac09fa0423004aff3a'
CONFIG='9057aecd14e1a8bb2ef9613be75cabf83bfad80728b8252bad07f5c8bd4f5d00'
JAVA='75fc4bd3b528a2058a94fa2249a620c73c0717d652e9a072be1e13ba2fcc10dc'
LEVEL='e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0'
MARKER='Five-Field-Fabric-Preflight.json'
REGIONS={
'region/r.-3.4.mca':('f7a7277d1d9e0bafce251e6d6ee863c0c1540bb717f388b04410b005cf74c0a0','31350ce557a3dceb2d5808920adb28bd4a490076e289431602bb8b7074cda8b2'),
'region/r.-4.-2.mca':('558dcfab6027e298305cd11d326ae09658df7eccd8667d67b961dd20f0c58e35','30725f1241859007f5f146e886b9ed4cfa445a7d4c87bd04dd25440665c1d8ab'),
'region/r.1.1.mca':('e8b9614f9714a8f75a8277af67d76d8c9942c3bff6c72a2141bb69b24bd7c5fd','88926378a3c7efa7448bd5259a9c7be16bdf2f35ffe3535388d0c71f3673cab6'),
'region/r.4.-2.mca':('4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a','7b8c0e5a19a17929f087ffee0e38fb4bf10ac44a06a2ddd0fcb4367d0b3963f9'),
}
SIGNED=(
 ('stillwing_sanctuary',(-1176,116,-502),'polished_andesite'),
 ('stormlee_sanctuary',(672,79,290),'andesite'),
 ('emberwell_sanctuary',(-896,104,673),'polished_tuff'),
 ('rimefold_moraine_contact',(-1690,95,-634),None),
 ('rimefold_upper',(-1652,105,-717),None),
 ('slatewake_moraine_contact',(-1969,102,-684),None),
 ('slatewake_driftglass_north',(-1838,116,-849),'stone_bricks'),
 ('splitreed_old_west_bank',(883,74,628),'tuff'),
 ('splitreed_lee_saddle',(924,71,703),None),
 ('kilnward_old_north_road',(-1132,131,2230),None),
 ('kilnward_dry_vent_stand',(-1086,119,2273),None),
 ('gustbreak_old_south_road',(2166,146,-919),'smooth_basalt'),
 ('gustbreak_gauge',(2332,169,-839),None),
)
STRUCTURE=(('slatewake_north_lintel',(-1838,121,-849),'polished_andesite'),
           ('kilnward_ochre_vent_lip',(-1081,124,2269),'yellow_terracotta'),
           ('gustbreak_copper_gauge',(2323,169,-840),'copper_block'))
POLICY={'online-mode':'true','white-list':'true','enforce-whitelist':'true','enforce-secure-profile':'true',
        'server-ip':'127.0.0.1','enable-rcon':'false','enable-query':'false','enable-command-block':'false',
        'level-name':WORLD,'server-port':'25565'}

def need(ok,msg):
    if not ok:raise ValueError(msg)

def exact(path,pin):
    need(path.is_file() and not path.is_symlink(),'not a plain exact source file')
    b=path.read_bytes()
    need(sha(b)==pin,'exact source digest mismatch: '+path.name)
    return b

def identity(raw):
    d=NBT(gzip.decompress(raw)).root()['Data']
    names=('LevelName','GameType','Difficulty','allowCommands','hardcore','SpawnX','SpawnY','SpawnZ',
           'WorldGenSettings','GameRules')
    return dict({k:d[k] for k in names},border={k:v for k,v in d.items() if k.startswith('Border')})

def geom_witnesses(before,after,extra_signed=(),extra_structure=(),*,extra_palettes=None):
    extra_palettes=extra_palettes or {}
    @lru_cache(maxsize=64)
    def chunk(cx,cz,old):
        name=f'region/r.{cx//32}.{cz//32}.mca'
        p=records((before if old else after)[name]).get(chunk_key(cx,cz))
        if not p:return {}
        if name in extra_palettes:
            return parse_chunk(payload(p),cx,cz,**extra_palettes[name])
        if name in ('region/r.-4.-2.mca','region/r.1.1.mca','region/r.4.-2.mca'):
            return parse_chunk(payload(p),cx,cz,persistent_spruce=True,
                              extra_dry={'moss_block'} if name=='region/r.4.-2.mca' else ())
        return decode(p,cx,cz,name)
    def block(x,y,z,old=False):
        return chunk(x//16,z//16,old).get((x%16,y,z%16),'minecraft:air')
    result={}
    for key,(x,y,z),mat in SIGNED+extra_signed:
        floor=block(x,y-1,z)
        need(floor!='minecraft:air' and (mat is None or floor=='minecraft:'+mat)
             and all(block(x,y+h,z)=='minecraft:air' for h in range(3)),'stale signed footing: '+key)
        if 'sanctuary' in key or 'contact' in key or '_old_' in key:
            need(floor==block(x,y-1,z,True) and all(block(x,y+h,z,True)=='minecraft:air' for h in range(3)),
                 'original sanctuary or road contact changed: '+key)
        result[key]={'anchor':[x,y,z],'blocks':[[x,y-1,z,floor],*[[x,y+h,z,'minecraft:air'] for h in range(3)]],
                     'chunk':[x//16,z//16]}
    for key,(x,y,z),mat in STRUCTURE+extra_structure:
        need(block(x,y,z)=='minecraft:'+mat, 'stale signed marker block')
        result[key]={'anchor':[x,y,z],'blocks':[[x,y,z,'minecraft:'+mat]],'chunk':[x//16,z//16]}
    return result

def stage(archive,geometry,proof,cache,config,root):
    exact(archive,SOURCE);exact(geometry,GEO)
    p=json.loads(exact(proof,PROOF))
    need(p['sourceGeometry']==PARENT and p['outputGeometry']==GEO and p['resultRegion']==REGIONS['region/r.4.-2.mca'][1]
         and p['officialOfflineMojangDecode'] is True and p['launchReady'] is False and p['serverStarted'] is False,
         'unexpected five-field composition ancestry')
    return assemble(archive,geometry,cache,config,root)

def assemble(archive,geometry,cache,config,root,*,geometry_pin=GEO,parent=PARENT,region_pins=REGIONS,
             marker=MARKER,schema='origins/private-five-field-fabric-stage/1',extra_signed=(),extra_structure=(),extra_palettes=None):
    cfg=exact(config,CONFIG)
    need(json.loads(cfg)['enableSpawning'] is False,'Cobblemon spawning must stay disabled')
    with ZipFile(geometry) as g, ZipFile(archive) as a:
        geo=json.loads(g.read('geometry-receipt.json'))['regions']
        source=json.loads(a.read('World-Region-SHA256.json'))
        need(source['source_archive_sha256']==BASE and set(source['regions'])==set(geo) and len(geo)==42,'wrong baseline/region membership')
        before={n:a.read(WORLD+'/'+n) for n in geo}
        after={n:g.read(n) for n in geo}
        need(all(sha(before[n])==source['regions'][n] and sha(after[n])==geo[n]['sha256'] for n in geo)
             and {n for n in geo if before[n]!=after[n]}==set(region_pins),'changed regions beyond the exact permitted set')
        need(all((sha(before[n]),sha(after[n]))==pair for n,pair in region_pins.items()),'latest terrain digest disagreement')
        pack_hashes=json.loads(a.read('Trial-Verification.json'))['pack_sha256']
        rawlevel=a.read(WORLD+'/level.dat')
        need(sha(rawlevel)==LEVEL and len(pack_hashes)==18 and 'ORIGINS-Field-Signs-OFF.zip' in pack_hashes,'not the full approved canonical Fabric save')
        checks=geom_witnesses(before,after,extra_signed,extra_structure,extra_palettes=extra_palettes)
        world_identity=identity(rawlevel)
        need(world_identity['GameRules'].get('doMobSpawning')=='false'
             and world_identity['WorldGenSettings']['seed']==0,'unexpected MobSpawning or held world identity')
    need(not root.exists() and not root.is_symlink(),'requires a new isolated stage directory')
    root.mkdir(mode=0o700)
    extract(archive,root)
    count=stage_exact_cache(cache,root)
    need(count==13,'unreviewed Fabric cache inventory')
    cfgfile=root/'config/cobblemon/main.json'
    cfgfile.parent.mkdir(parents=True)
    cfgfile.write_bytes(cfg)
    (root/'ops.json').write_text('[]\n')
    need(all(properties(root/'server.properties').get(k)==v for k,v in POLICY.items()),'exact closed launch policy')
    need(json.loads((root/'whitelist.json').read_text())==[],'whitelist must be empty')
    for n in region_pins:(root/WORLD/n).write_bytes(after[n])
    need({str(p.relative_to(root/WORLD)):sha(p.read_bytes()) for p in (root/WORLD/'region').iterdir()}
         =={n:row['sha256'] for n,row in geo.items()},'staged world region digest mismatch')
    need(sha((root/WORLD/'level.dat').read_bytes())==LEVEL,'staged level metadata changed')
    need({p.name:sha(p.read_bytes()) for p in (root/WORLD/'datapacks').iterdir()}==pack_hashes,'unexpected optional pack or dropped canonical pack')
    for n in ('eula.txt','logs','server.jar',WORLD+'/session.lock',WORLD+'/playerdata'):
        need(not (root/n).exists(),'stage already hosted or is boot-ready '+n)
    receipt=dict(schema=schema,sourceZipSha256=SOURCE,geometrySha256=geometry_pin,
        parentGeometrySha256=parent,fabricCacheReceiptSha256=CACHE,cobblemonConfigSha256=CONFIG,
        sourceLevelSha256=LEVEL,worldIdentity=world_identity,networkPolicy=POLICY,emptyWhitelist=True,
        regionCount=42,unchangedRegions=42-len(region_pins),regionHashes={n:row['sha256'] for n,row in geo.items()},
        changedRegions={n:{'before':x,'after':y} for n,(x,y) in region_pins.items()},
        canonicalPacks=pack_hashes,fieldSignsIncludedAndGateMustStayOff=True,optionalPacks=False,
        exactFabricCacheFiles=count,signedWitnesses=checks,vanillaSpawning=False,cobblemonSpawning=False,
        eulaAccepted=False,serverStarted=False,gameplayVerified=False)
    (root/marker).write_bytes(dump(receipt))
    return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('archive','geometry','proof','cache','config','root'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(stage(**vars(a)),indent=2,sort_keys=True))
