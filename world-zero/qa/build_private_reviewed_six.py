"""Compose the exact six reviewed private terrain regions. Offline only."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from math import ceil, dist, floor
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from preflight_private_overlay_set import (OVERLAYS, HOSTED, WORLD, REGION_DIR, TRIPLE_DIFF,
    pack_summary, verify_terrain_witnesses, verify_rehearsals, need, digest)
from build_reviewed_terrain_pair import GUIDE, GUIDE_DIGESTS, CHANGED_RECEIPTS
from build_reviewed_terrain_triple import PIN
from build_exploration_save import zip_item
from verify_anvil_with_minecraft import audit
from galespine_lee_spall import records, payload, chunk_key, walk
from frostpine_deadice_fan import WEST, EAST, trace
from whiteout_lee_baffle import RIDGE, LINTEL

TREE='region/r.-3.-1.mca'
WHITE='region/r.-2.-5.mca'
ASH='region/r.-2.1.mca'
GALE='region/r.4.-2.mca'
STAGE33='1a817bbf0ca946ff3914dda89e1f6fae1ac0cd2b80fbe380d4f8d67716065d6b'
TRIPLE_PINS=json.loads(PIN.read_bytes())
APPROACH='73e4a8d24a5c9fa36dc436452ab17731da74223123eb77191b88c009d485b764'
# Literal source packages, plus the actual standalone native receipts.
PINS = {
 TREE: ('frostpine','3b069dac20b037bf0c33413fce08f3aee24c6e72acb5991af63a77ca3e3840c8',
        '38e6fa59c53dbeb7f860bb6b46997c17cf72fc5de69c6b4880d5725f33972b40',
        '54b071e78ddecaf8b3c55dbc7f5275268b29f7318914e6a34c1be31f113c5f71',
        62,55840,59,'14d5a19647fd70e3bd4cc6e116ffba64559a5804d6fdb84d0103cbae70c585fe',
        'frostpineDeadice','frostpine-deadice-only'),
 WHITE: ('whiteout','2a269e4bff885957e2f3919dc442d1ab4f8a268570e460fb443379f06dc4654f',
        '32001860b905d79e110b65f1815aa159920bb0128759546e129b70a3544307d5',
        '2f24620b5fe62a8dae1258286400a71e7cfe2a145ae8c93ef495fff030cc14a8',
        1,8,0,'9c19afa2a41b116664ef25a7c26eb895943221df16eba2cbe96074cac897ef05',
        'whiteoutLeeLoop','whiteout-lee-loop-only'),
 ASH: ('ashford','e16e4a1a1b996d14d0df23c491336af9704f4350b81d8803249c382c284f6a2b',
       '6c407b80d2cf9254e23396fda3e9cd3fcd5bbe1cef010a155a3de27d0b878d20',
       '2f2f31ef1864fe90c290a56e0a03af61a9947613b5f1d43d12372566e99f0126',
       1,4,0,'21b4eeb696a5182b084fb5ab428ba68b20d53b5cce3fa84307b3cd14ec2aaf36',
       'ashfordShaleBench','ashford-shale-bench-only'),
}
TRIPLE_BLOCK_COUNTS={'region/r.-3.-4.mca':1674,'region/r.0.4.mca':2658,GALE:42}
ASH_PLAN='8169c3a0bef0568cf6c60ba391dc2f13fcb8fb93ff8fa6b43585b5bf8f64874e'


def sha(data):
    return sha256(data).hexdigest()


def dump(obj):
    return (json.dumps(obj,indent=2,sort_keys=True)+'\n').encode()


def exact(path,expected):
    need(digest(path)==expected,'unreviewed SHA-256: '+str(path))
    return path


def coords(name):
    _,rx,rz,_=Path(name).name.split('.')
    return int(rx),int(rz)


def decode(packet,cx,cz,name):
    # Special palettes are accepted only in the independently pinned region.
    from offline_anvil import parse_chunk
    return parse_chunk(payload(packet),cx,cz,extra_dry={'moss_block'} if name==GALE else (),
                       persistent_spruce=name==TREE)


def region_diff(name,old,new,count,adds,new_chunks):
    a,b=records(old),records(new)
    need(a.keys()<=b.keys() and len(b.keys()-a.keys())==new_chunks
         and old[4096:8192]==new[4096:8192], 'chunk membership or timestamp drift: '+name)
    rx,rz=coords(name)
    dirty=set()
    changed={}
    new_columns=0
    material=Counter()
    for i in b:
        if a.get(i)==b[i]:
            continue
        x,z=32*rx+i%32,32*rz+i//32
        dirty.add((x,z))
        before=decode(a[i],x,z,name) if i in a else {}
        after=decode(b[i],x,z,name)
        need(all(after.get(k)==v for k,v in before.items()),'replaced or removed block: '+name)
        new_columns+=len({(i,k) for i,j,k in after}-{(i,k) for i,j,k in before})
        for (i,j,k),m in after.items():
            if (i,j,k) not in before:
                changed[16*x+i,j,16*z+k]=m
                material[m]+=1
    need(len(dirty)==count and len(changed)==adds,'unreviewed exact chunk/block differential: '+name)
    return dirty,changed,new_columns,len(b),material


class Terrain:
    def __init__(self, baseline, variants):
        self.baseline=baseline
        self.variants=variants

    @lru_cache(maxsize=60)
    def region(self,name):
        return records(self.variants[name] if name in self.variants else self.baseline.read(WORLD+'/'+name))

    @lru_cache(maxsize=280)
    def chunk(self,cx,cz):
        name=f'region/r.{cx//32}.{cz//32}.mca'
        packet=self.region(name).get(chunk_key(cx,cz))
        return decode(packet,cx,cz,name) if packet else {}

    def cell(self,p):
        x,y,z=p
        return self.chunk(x//16,z//16).get((x%16,y,z%16))

    def footing(self,feet):
        x,y,z=feet
        return tuple(self.cell((x,y+h,z)) for h in (-1,0,1,2))


def path_matches(a,b,trail):
    for p in map(tuple,trail):
        old,new=a.footing(p),b.footing(p)
        need(old==new and old[0] is not None and old[1:3]==(None,None),
             'reviewed footing or clearance drifted: '+str(p))
    return len(trail)


def ray_matches(a,b,eye,point):
    steps=max(1,ceil(dist(eye,point)*40))
    for i in range(steps+1):
        p=tuple(floor(u+(v-u)*i/steps) for u,v in zip(eye,point))
        need(a.cell(p)==b.cell(p),'reviewed sightline voxel changed at '+str(p))


def local_whiteout(old):
    rx,rz=coords(WHITE)
    result={}
    for i,packet in records(old).items():
        cx,cz=rx*32+i%32,rz*32+i//32
        for (x,y,z),m in decode(packet,cx,cz,WHITE).items():
            u,v=16*cx+x,16*cz+z
            if -801<=u<=-594 and -2410<=v<=-2228:
                result[u,y,v]=m
    return result


def validate_routes(baseline, triple, variants, newproof, args):
    signed=json.loads(triple.read('Region-Preview-Verification.json'))
    old=Terrain(baseline,{})
    base_triple=Terrain(triple,{})
    final=Terrain(triple,variants)
    canonical=[tuple(w['feet']) for key in ('waypoints','stormlee_first_hunt_trail')
               for w in signed[key]]
    for p in canonical:
        need(old.footing(p)==base_triple.footing(p)==final.footing(p),'canonical anchor changed: '+str(p))
    for p in ((-1004,87,619),(-1012,86,623),(-1017,86,627)):
        need(old.footing(p)==final.footing(p),'Ashford original stance changed')
    rf=Terrain(baseline,{TREE:variants[TREE]})
    deadice=[[(x,y,z) for x,z,y in trace(lane)] for lane in (WEST,EAST)]
    fcounts=[path_matches(rf,final,trail) for trail in deadice]
    need(fcounts==[95,146],'Frostpine signed trails changed length')
    rw=Terrain(baseline,{WHITE:variants[WHITE]})
    approach=json.loads(exact(args.whiteout_approach,APPROACH).read_bytes())
    signedrows=[tuple(p) for p in approach['route'][-21:]]
    branch=walk(local_whiteout(baseline.read(WORLD+'/'+WHITE)),RIDGE,LINTEL)
    need(signedrows[-1]==RIDGE and len(branch)==53,'Whiteout signed exterior geometry differs')
    wcount=path_matches(rw,final,signedrows+branch[1:])
    wint=[v['feet'] for v in newproof[WHITE]['interior']['witnesses'].values()]
    icount=path_matches(rw,final,wint)
    for proof in newproof[WHITE]['exteriorSightlines'].values():
        x,y,z=proof['feet']
        ray_matches(rw,final,(x,y+1.62,z),[i+.5 for i in proof['target']])
    ra=Terrain(baseline,{ASH:variants[ASH]})
    ash=json.loads(exact(args.ashford_plan,ASH_PLAN).read_bytes())
    acount=[path_matches(ra,final,entry[direction])
            for entry in ash['independent_dry_retreats'].values() for direction in ('outbound','return')]
    need(acount==[43,43,54,54],'Ashford route literal coordinate membership drifted')
    for p in ash['footprint_cells']:
        need(final.footing(p)==ra.footing(p) and final.footing(p)[1:]==(None,None,None),
             'Ashford four-layer bench witness changed')
    for stand in ((-1004,87,619),(-1012,86,623)):
        for lamp in ((-985,95,609),(-983,92,610),(-1037,95,611)):
            ray_matches(old,final,(stand[0]+.5,stand[1]+1.62,stand[2]+.5),tuple(v+.5 for v in lamp))
    return {'canonicalAnchorCount':len(canonical),'deadiceTrailCells':fcounts,'whiteoutExteriorCells':wcount,
            'whiteoutInteriorGroundAnchors':icount,'whiteoutComparedEyeRays':6,'ashfordRouteCells':acount,
            'ashfordBenchCells':len(ash['footprint_cells']),'ashfordComparedSignedEyeRays':6}


def build(args):
    need(not args.output.exists() and not args.output.is_symlink(),'choose a new output directory')
    exact(args.hosted,HOSTED); exact(args.whiteout_source,STAGE33)
    exact(args.triple,TRIPLE_PINS['rehearsalSha256'])
    exact(args.triple_geometry,TRIPLE_PINS['geometrySha256'])
    _,packs,tripledirty=verify_rehearsals(args.hosted,args.triple)
    native_proofs={}
    overrides={}
    for name,(tag,pin,base_sha,candidate_sha,n,add,new_chunks,native_sha,key,mode) in PINS.items():
        with ZipFile(exact(getattr(args,tag),pin)) as z:
            overrides[name]=z.read(name)
        need(sha(overrides[name])==candidate_sha,'wrong exact literal region: '+name)
        raw=json.loads(exact(getattr(args,tag+'_native'),native_sha).read_bytes())
        need(raw['passes'] is True and raw['cleanStop'] is True and raw['scope']==mode and
             raw['sourceZipSha256']==(STAGE33 if name==WHITE else HOSTED)
             and raw['cobblemonLoaded'] is False and raw['microsoftAuthenticated'] is False,
             'expected separately earned Vanilla walk receipt')
        case=raw['checks'][key]
        need(case['candidateRegionSha256']==candidate_sha and
             case.get('forcedMovesAfterSetup',case.get('forcedCorrections'))==0,
             'standalone native receipt not tied to literal region')
        native_proofs[name]=case

    with (ZipFile(args.hosted) as base, ZipFile(args.whiteout_source) as stage,
          ZipFile(args.triple) as before, ZipFile(args.triple_geometry) as old_geo,
          TemporaryDirectory(dir=args.output.parent) as temp):
        bm,sm=base.namelist(),stage.namelist()
        need(bm==sm and [n for n in bm if base.read(n)!=stage.read(n)]==[GUIDE]
             and tuple(sha(z.read(GUIDE)) for z in (base,stage))==GUIDE_DIGESTS,
             'Whiteout variant differs from host beyond the reviewed document')
        geo=json.loads(old_geo.read('geometry-receipt.json'))
        regions=set(geo['regions'])
        need(len(regions)==42 and not (set('region/'+n for n in TRIPLE_DIFF)&overrides.keys()),
             'wrong region membership or candidate collisions')
        for name in regions:
            need(old_geo.read(name)==before.read(WORLD+'/'+name),'triple geometry and runtime differ')
        changes={}
        all_dirty={}
        extra_columns=0
        chosen={}
        for name in sorted(regions):
            prior=before.read(WORLD+'/'+name)
            old=base.read(WORLD+'/'+name)
            later=overrides.get(name,prior)
            chosen[name]=later
            if old==later:
                continue
            if name in overrides:
                _,_,source_sha,_,count,added,new_chunks,_,_,_=PINS[name]
                need(old==prior and sha(old)==source_sha,'candidate base already altered: '+name)
            else:
                count,added,new_chunks=TRIPLE_DIFF[Path(name).name],TRIPLE_BLOCK_COUNTS[name],0
            dirty,voxel,newly,chunks,materials=region_diff(name,old,later,count,added,new_chunks)
            if name not in overrides:
                need(dirty==set(tripledirty[Path(name).name]),
                     'reviewed triple dirty-chunk membership changed: '+name)
            all_dirty[Path(name).name]=dirty
            changes[name]={'baselineRegionSha256':sha(old),'candidateRegionSha256':sha(later),
                'changedChunks':sorted(dirty),'newChunks':new_chunks,'addedBlocks':len(voxel),
                'newColumns':newly,'addedMaterialCounts':materials,'replacedOrRemoved':0,
                'standaloneNativeReceiptSha256':PINS[name][7] if name in overrides else None}
            if name in overrides:
                geo['regions'][name].update(chunks=chunks,dry_blocks=geo['regions'][name]['dry_blocks']+added,
                                            sha256=sha(later))
                extra_columns+=newly
                geo['dry_blocks']+=added
                geo['terrain_chunks']+=new_chunks
        need(set(changes)==set(TRIPLE_BLOCK_COUNTS)|overrides.keys(),'wrong six-region composition')
        geo['dry_columns']+=extra_columns

        overlays=[args.overlays/name for name in OVERLAYS]
        for p in overlays:
            exact(p,OVERLAYS[p.name])
        _,fp=pack_summary([],overlays)
        verify_terrain_witnesses(all_dirty,fp)
        witnesses=validate_routes(base,before,overrides,native_proofs,args)
        scratch=Path(temp)
        outgeo=scratch/'ORIGINS-Private-Reviewed-Six-Geometry.zip'
        with ZipFile(outgeo,'x') as z:
            for name,raw in sorted(chosen.items()):
                zip_item(z,name,raw)
            zip_item(z,'geometry-receipt.json',dump(geo))
            zip_item(z,'README.txt',b'Optional terrain-only six-region review. No release or play approval.\n')
        audit(outgeo,args.java,args.server_jar)

        outsave=scratch/'ORIGINS-Private-Reviewed-Six-Rehearsal.zip'
        gsha=digest(outgeo)
        meta=json.loads(before.read('Region-Preview-Verification.json'))
        meta.update({'sha256':gsha,'dry_blocks':geo['dry_blocks'],'dry_columns':geo['dry_columns'],
                     'terrain_chunks':geo['terrain_chunks'],'private_six_region_optional_review':True,
                     'inherited_route_metrics_not_remeasured':True,'combined_gameplay_verified':False})
        trial=json.loads(before.read('Trial-Verification.json'))
        trial['region_sha256']=gsha
        trial['private_six_region_not_launch_approved']=True
        region_doc={'source_archive_sha256':gsha,'regions':{n:sha(b) for n,b in chosen.items()}}
        updates={'Region-Preview-Verification.json':dump(meta),'Trial-Verification.json':dump(trial),
                 'World-Region-SHA256.json':dump(region_doc)}
        with ZipFile(outsave,'x') as z:
            for name in before.namelist():
                raw=(chosen[name[len(WORLD)+1:]] if name.startswith(REGION_DIR) else
                     updates[name] if name in updates else before.read(name))
                zip_item(z,name,raw)
        with ZipFile(outsave) as z:
            expected=CHANGED_RECEIPTS|{WORLD+'/'+n for n in overrides}
            need(z.namelist()==before.namelist() and
                 {n for n in z.namelist() if z.read(n)!=before.read(n)}==expected,
                 'assembled archive changed an unrelated payload')
            need(all(z.read(WORLD+'/'+n)==b for n,b in chosen.items()),'packaged native bytes drifted')
        proof={'schema':'origins/private-six-region-review/1','hostedSha256':HOSTED,
            'whiteoutSourceDiffersByDocumentationOnly':True,'tripleSha256':TRIPLE_PINS['rehearsalSha256'],
            'geometrySha256':gsha,'rehearsalSha256':digest(outsave),'regionCount':len(chosen),
            'changesVersusHosted':changes,'vanillaOfficialAnvilDecode':True,'terrainChunks':geo['terrain_chunks'],
            'dryBlocks':geo['dry_blocks'],'unchangedCanonicalPackCount':len(packs),'levelDatUnchanged':True,
            'allDefaultGatesUnarmed':True,'retainedFiveOverlayStaticWitnessBuffers':True,
            'routeWitnessChecks':witnesses,'gameplayServerStarted':False,'combinedGameplayVerified':False,
            'authenticatedClientVerified':False,'launchAllowlistAdded':False,'defaultWorldChanged':False}
        args.output.mkdir(exist_ok=False)
        for artifact in (outgeo,outsave):
            (args.output/artifact.name).write_bytes(artifact.read_bytes())
        (args.output/'Private-Reviewed-Six-Proof.json').write_bytes(dump(proof))
        return proof


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('hosted','whiteout-source','triple','triple-geometry','frostpine','whiteout','ashford',
                 'frostpine-native','whiteout-native','ashford-native','whiteout-approach','ashford-plan',
                 'overlays','server-jar','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    if '/' in a.java:
        a.java=str(Path(a.java).resolve())
    proof=build(a)
    print(dump({k:proof[k] for k in ('geometrySha256','rehearsalSha256','routeWitnessChecks')}).decode(),end='')


if __name__=='__main__':
    main()
