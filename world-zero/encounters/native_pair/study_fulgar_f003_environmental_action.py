"""Unapproved conditional stock battle-only environmental action for a blocked F003 solo root."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,subprocess
from verify_reedglass_optional_pair import CATALOG,JAR,sha,need
from simulate_guardian_multi import SHOWDOWN,learned
from rooted_guardians import native_index
from check_stage33_guardian_witnesses import STAGE
OPTIONS=(
 ('natural-splash-only',{}),('existing-finite-tackle',{'tackle':5}),
 ('grounding-mud-slap-one',{'tackle':5,'mudslap':1}),('grounding-mud-slap-two',{'tackle':5,'mudslap':2}),
 ('grounding-mud-slap-three',{'tackle':5,'mudslap':3}),
 ('grounding-mud-shot-one',{'tackle':5,'mudshot':1}),('grounding-mud-shot-two',{'tackle':5,'mudshot':2}),
 ('mechanical-rock-smash-two',{'tackle':5,'rocksmash':2}),('mechanical-rock-smash-three',{'tackle':5,'rocksmash':3}),
)
def run(stage,catalog,jar,node,seeds,out,seed_start=1):
    need(sha(stage.read_bytes())==STAGE and sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR,'wrong exact stage/native sources')
    need(32<=seeds<=64 and 1<=seed_start<=10000,'bounded fixed seeds')
    idx=native_index(jar)
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong engine')
        mag=json.loads(z.read(idx['magikarp']));g=json.loads(z.read(idx['magnemite']))
        natural={int(m.split(':')[0]):m.split(':')[1] for m in mag['moves'] if m.split(':')[0].isdigit()}
        need(natural=={1:'splash',15:'tackle',25:'flail'},'changed blocked root natural moves')
        players=[]
        for level in (6,8):
            for label,charges in OPTIONS:
                need(all(not learned(mag,m,level) for m in charges),'environmental action falsely natural')
                players.append(dict(species='Magikarp',root='F003',role='Warrior',level=level,moves=['splash',*charges],ability=mag['abilities'][0],
                    scenarioCharges=charges,scenarioVariant=label,requiresSeparateGroundingControlProof=any(m!='tackle' for m in charges)))
        guards=[]
        for lvl,rhythm,pressure in ((8,2,2),(6,4,3)):
            moves=['tackle','thundershock'];need(all(learned(g,m,lvl) for m in moves),'illegal stock guardian move')
            guards.append(dict(species='Magnemite',level=lvl,moves=moves,ability=g['abilities'][0],variant=f'level{lvl}-rhythm{rhythm}',
                typedCadence=True,basic='tackle',signature='thundershock',rhythm=rhythm,pressureRhythm=pressure))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(engine)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe engine')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(players=players,guardians=guards,seeds=seeds,seedStart=seed_start)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('study_reedglass_poliwag_stage33.cjs')),str(p),str(inp)],text=True,timeout=180))
    result.update(schema='origins/fulgar-f003-conditional-environmental-stock-action-study/1',stageArchiveSha256=STAGE,catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,
                  actualNativeServer=False,actualNativeClient=False,actualNativeCloneInvoked=False,groundingControlGrantImplemented=False,actualClassEffect=False,authorization=False,
                  originalNaturalMoves=natural,stockStatsUnmodified=True)
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('stage','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32);p.add_argument('--seed-start',type=int,default=1)
    a=p.parse_args();run(a.stage,a.catalog,a.jar,a.node,a.seeds,a.out,a.seed_start)
