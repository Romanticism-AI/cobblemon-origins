"""Stage the exact reviewed six-region run without starting a JVM or accepting EULA."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

QA = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(QA))
from build_private_reviewed_six import HOSTED, APPROACH, ASH_PLAN, TREE, WHITE, ASH, PINS, exact
from build_reviewed_terrain_triple import PIN
from frostpine_deadice_fan import WEST, EAST, trace, read_region
from whiteout_lee_baffle import RIDGE, LINTEL, read_region as read_whiteout_region
from galespine_lee_spall import walk
from prepare import WORLD, prepare

CANDIDATE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
PROOF='a3ac40cab1d5717203db4f9a3f2f9c745e448147ec4c99195f38d35dd39412c8'
GEOMETRY='c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
SIGNS='ORIGINS-Field-Signs-OFF.zip'


def need(ok,label):
    if not ok:
        raise ValueError(label)


def sha(raw):
    return sha256(raw).hexdigest()


def write_plan(dst,name,data):
    with (dst/name).open('x',encoding='utf-8') as f:
        json.dump(data,f,separators=(',',':'))
        f.write('\n')


def stage(candidate, proof, triple, hosted, whiteout_approach, ashford_plan, server_jar, output):
    # Verify all inputs before writing even a disposable workspace.
    exact(candidate,CANDIDATE); exact(proof,PROOF); exact(hosted,HOSTED)
    pin=json.loads(PIN.read_bytes())['rehearsalSha256']
    exact(triple,pin); exact(whiteout_approach,APPROACH); exact(ashford_plan,ASH_PLAN)
    independent=json.loads(proof.read_bytes())
    all_changes=independent['changesVersusHosted']
    need(independent['rehearsalSha256']==CANDIDATE and independent['geometrySha256']==GEOMETRY and
         independent['tripleSha256']==pin and independent['hostedSha256']==HOSTED and
         independent['vanillaOfficialAnvilDecode'] is True and independent['launchAllowlistAdded'] is False and
         len(all_changes)==6, 'unexpected composed terrain lineage')
    with ZipFile(candidate) as c, ZipFile(triple) as t, ZipFile(hosted) as b:
        def region_files(z):
            return {n for n in z.namelist() if n.startswith(WORLD+'/region/')}
        regions=region_files(c)
        need(regions==region_files(t)==region_files(b) and len(regions)==42, 'unexpected region set')
        need({n.removeprefix(WORLD+'/') for n in regions if c.read(n)!=b.read(n)}==set(all_changes),
             'candidate differs from hosted beyond its six exact changed regions')
        need(all(sha(c.read(WORLD+'/'+n))==v['candidateRegionSha256'] for n,v in all_changes.items()),
             'exact region content differs from composed proof')
        need(c.namelist()==t.namelist(), 'unexpected candidate files')
        allowed={'World-Region-SHA256.json','Region-Preview-Verification.json','Trial-Verification.json',
                 *(WORLD+'/'+n for n in PINS)}
        need({n for n in c.namelist() if c.read(n)!=t.read(n)}==allowed,
             'unexpected canonical pack, level.dat, policy, or extra content change')
        packed={n.rsplit('/',1)[-1]:sha(c.read(n)) for n in c.namelist() if n.startswith(WORLD+'/datapacks/')}
        need(len(packed)==18 and json.loads(c.read('Trial-Verification.json'))['pack_sha256']==packed,
             'unexpected canonical runtime inventory')
        need(sha(c.read(WORLD+'/'+TREE))==PINS[TREE][3] and sha(c.read(WORLD+'/'+WHITE))==PINS[WHITE][3]
             and sha(c.read(WORLD+'/'+ASH))==PINS[ASH][3], 'incorrect independent terrain candidate')
        _,blocks=read_region(c.read(WORLD+'/'+TREE),spruce=True)
        frostpine=[[(x,y,z,blocks[x,y-1,z]) for x,z,y in trace(p)] for p in (WEST,EAST)]
        # Same palette normalization and bounded path window as the exact
        # standalone native Whiteout launcher. The consolidation decoder's
        # palette is namespaced, but Mineflayer's Block.name is not.
        def local_whiteout(raw):
            return {p:m for p,m in read_whiteout_region(raw)[1].items()
                    if -801<=p[0]<=-594 and -2410<=p[2]<=-2228}
        source_white, candidate_white=map(local_whiteout,(b.read(WORLD+'/'+WHITE),c.read(WORLD+'/'+WHITE)))
        signed=[tuple(p) for p in json.loads(whiteout_approach.read_bytes())['route'][-21:]]
        branch=walk(source_white,RIDGE,LINTEL)
        need(signed[-1]==RIDGE and len(branch)==53 and walk(candidate_white,RIDGE,LINTEL)==branch,
             'changed exact Whiteout exterior geometry')
        whiteout=[(x,y,z,source_white[x,y-1,z]) for x,y,z in signed+branch[1:]]
        need([len(path) for path in frostpine]==[95,146] and len(whiteout)==73
             and all(row[3] in ('calcite','andesite') for row in whiteout),
             'empty or incomplete independently reviewed trails')
    prepare(candidate,output,server_jar)
    need((output/'source.sha256').read_text().strip()==CANDIDATE, 'archive changed during staging')
    packdir=output/WORLD/'datapacks'
    need({p.name:sha(p.read_bytes()) for p in packdir.iterdir()}==
         {k:v for k,v in packed.items() if k!=SIGNS},'staged copy does not contain exactly 17 Vanilla canonical packs')
    write_plan(output,'Frostpine-Deadice-Fan-Trail.json',frostpine)
    write_plan(output,'Whiteout-Lee-Baffle-Trail.json',whiteout)
    with (output/'Ashford-Shale-Bench-Proof.json').open('xb') as f:
        f.write(ashford_plan.read_bytes())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('candidate','proof','triple','hosted','whiteout-approach','ashford-plan','server-jar','output'):
        p.add_argument('--'+n,type=Path,required=True)
    stage(**vars(p.parse_args()))
