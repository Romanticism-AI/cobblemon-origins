"""Eight canonical pair boss species at actual character admission levels; Reedglass reviewed separately."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,subprocess
from verify_reedglass_optional_pair import ROOT,CATALOG,JAR,sha,need
from simulate_guardian_multi import SHOWDOWN,SITES,SUPPORT_BASIC,PAIRS,MOVES,norm,learned
from study_guardian_multi_balance import EXTRA,EXTRA_MOVES
from guardian_loadouts import compile_loadouts
from rooted_guardians import native_index
from check_stage33_guardian_witnesses import STAGE
LEVEL={'moraine':3,'cinderline':3,'iceglass':6,'fulgar':6,'blackglass':6,'whiteout':10,'thunderhead':10,'ashencrown':10}
def run(stage,catalog,jar,node,seeds,out,seed_start=1,selection=None):
    need(sha(stage.read_bytes())==STAGE and sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR,'wrong exact stage/native inputs')
    need(32<=seeds<=64 and 1<=seed_start<=10000,'bounded 32+ seeds')
    roots={norm(r['species']):r for r in json.loads(catalog.read_bytes())['registry']}
    profiles={r['dungeon']:r for r in compile_loadouts(catalog,jar,ROOT/'encounters/milestones.json')['rows']};idx=native_index(jar)
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong exact engine')
        def rootmon(name,level,realm):
            d=json.loads(z.read(idx[norm(name)]));r=roots[norm(name)];moves=[m for m in (MOVES|EXTRA_MOVES)[name] if learned(d,m,level)]
            need(moves and realm in r['realms'],'wrong natural realm/root')
            return dict(species=name,root=r['id'],role=r['class'],level=level,moves=moves,ability=d['abilities'][0],scenarioAffordance=None,scenarioPp=None)
        def specimen(site,level):
            p=profiles[site];name=p['species'].split(':')[-1];d=json.loads(z.read(idx[norm(name)]))
            moves=[m['id'] for m in p['moveOrder'] if learned(d,m['id'],level)];need(moves,'no stock native proposal moves at candidate level')
            return dict(species=name,level=level,moves=moves,ability=d['abilities'][0])
        cases=[]
        for site,(realm,support,basic,sig,opening,opening_turn,rhythm) in SITES.items():
            if selection and site not in selection:continue
            level=LEVEL[site];gl=profiles[site]['nativeLevel'];sl=profiles[support]['nativeLevel']
            variants=(('canonical-native-level-exact-typed-target',gl,sl,'typed'),
                      ('same-species-admission-plus1-separated-cadence',min(gl,level+1),min(sl,level),'separate-cadence'))
            if site=='fulgar':variants+= (('fulgar-stock-level6-support4-rhythm4',6,4,'run-parity-cadence'),('fulgar-stock-level7-support4-rhythm4',7,4,'run-parity-cadence'),('fulgar-stock-level7-support5-rhythm4',7,5,'run-parity-cadence'),('fulgar-stock-level6-support5-rhythm4',6,5,'run-parity-cadence'),('fulgar-stock-level8-support4-rhythm4',8,4,'run-parity-cadence'),('fulgar-stock-level8-support5-rhythm4',8,5,'run-parity-cadence'))
            for variant,g,s,offset in variants:
                guardian=specimen(site,g);helper=specimen(support,s)
                g_basic=basic if basic in guardian['moves'] else next((m for m in guardian['moves'] if m!=opening),guardian['moves'][0])
                g_sig=sig if sig in guardian['moves'] else g_basic
                s_basic=SUPPORT_BASIC[support] if SUPPORT_BASIC[support] in helper['moves'] else helper['moves'][0]
                for first,second in (*PAIRS[realm],*EXTRA[realm]):
                    for a,b in ((first,second),(second,first)):
                        cases.append(dict(label=f'{site}:{variant}:{a}:{b}',site=site,variant=variant,rootSeat=1,root=rootmon(a,level,realm),partner=rootmon(b,level,realm),
                            guardian=guardian,support=helper,basic=g_basic,signature=g_sig,supportBasic=s_basic,rhythm=4 if variant.startswith('fulgar-stock-') else rhythm,pressureRhythm=3 if variant.startswith('fulgar-stock-') else 2,offsetMode=offset,coordinated=False,
                            opening=opening if opening in guardian['moves'] else None,openingTurn=opening_turn))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(engine)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe pinned engine archive')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=cases,seeds=seeds,seedStart=seed_start)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('study_fulgar_stock_counterplay.cjs')),str(p),str(inp)],text=True,timeout=300))
    result.update(schema='origins/stage33-pair-guardian-native-admission-level-study/1',stageArchiveSha256=STAGE,catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,
                  actualNativeServer=False,actualNativeClient=False,actualClassEffect=False,authorization=False,stockStatsUnmodified=True)
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('stage','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32);p.add_argument('--seed-start',type=int,default=1);p.add_argument('--site',action='append')
    a=p.parse_args();run(a.stage,a.catalog,a.jar,a.node,a.seeds,a.out,a.seed_start,a.site)
