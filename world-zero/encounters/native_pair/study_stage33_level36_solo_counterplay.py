"""Five additional stock-solo fallback sites: native engine, exact admission levels, no class buffs."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,subprocess
from verify_reedglass_optional_pair import ROOT,CATALOG,JAR,sha,need
from simulate_guardian_multi import SHOWDOWN,SITES,PAIRS,MOVES,norm,learned
from study_guardian_multi_balance import EXTRA,EXTRA_MOVES
from guardian_loadouts import compile_loadouts
from rooted_guardians import native_index
from check_stage33_guardian_witnesses import STAGE
LEVEL={'moraine':3,'cinderline':3,'iceglass':6,'fulgar':6,'blackglass':6}
ADDITIONAL={
 'Articuno':{'Geodude':('tackle','magnitude'),'Rattata':('tackle','quickattack'),'Magikarp':('splash',),'Abra':('teleport',),'Poliwag':('watergun','bubble')},
 'Zapdos':{'Psyduck':('scratch','watergun','confusion'),'Budew':('absorb','megadrain'),'Dreepy':('astonish','bite','quickattack'),'Geodude':('tackle','magnitude'),'Magikarp':('splash',),'Diglett':('scratch','magnitude')},
 'Moltres':{'Geodude':('tackle','magnitude'),'Rattata':('tackle','quickattack'),'Magikarp':('splash',),'Nacli':('tackle','rockthrow')}
}
def run(stage,catalog,jar,node,seeds,out,seed_start=1,selection=None):
    need(sha(stage.read_bytes())==STAGE and sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR,'wrong exact stage/native inputs')
    need(32<=seeds<=64 and 1<=seed_start<=10000,'bounded 32+ seeds')
    roots={norm(r['species']):r for r in json.loads(catalog.read_bytes())['registry']};profiles={r['dungeon']:r for r in compile_loadouts(catalog,jar,ROOT/'encounters/milestones.json')['rows']};idx=native_index(jar)
    cases=[]
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong exact engine')
        for site,level in LEVEL.items():
            if selection and site not in selection:continue
            realm,_,basic,sig,opening,opening_turn,rhythm=SITES[site]
            samples=dict.fromkeys(n for pair in (*PAIRS[realm],*EXTRA[realm]) for n in pair)
            samples.update(ADDITIONAL[realm]);players=[]
            for name in samples:
                d=json.loads(z.read(idx[norm(name)]));r=roots[norm(name)];moves=[m for m in (MOVES|EXTRA_MOVES|ADDITIONAL[realm])[name] if learned(d,m,level)]
                need(moves and realm in r['realms'],'wrong exact native root '+name)
                mon=dict(species=name,root=r['id'],role=r['class'],level=level,moves=moves,ability=d['abilities'][0],scenarioAffordance=None,scenarioPp=None)
                players.append(mon)
                if (name=='Magikarp' and site in ('moraine','cinderline','fulgar')) or (name=='Abra' and site=='moraine'):
                    move,pp=('tackle',5) if name=='Magikarp' else ('confusion',2)
                    need(not learned(d,move,level),'temporary proposal wrongly native learned')
                    players.append(dict(mon,moves=[*moves,move],scenarioAffordance=move,scenarioPp=pp,scenarioSoloHostImplemented=False))
            need({p['role'] for p in players}=={'Guardian','Warrior','Rogue','Hunter','Mage','Priest'},'all six roles')
            profile=profiles[site];name=profile['species'].split(':')[-1];d=json.loads(z.read(idx[norm(name)]))
            guards=[]
            for variant,lv in [('canonical-native-level-exact-typed',profile['nativeLevel']),('same-species-admission-plus1',min(profile['nativeLevel'],level+1)),('same-species-exact-admission',level)]:
                moves=[m['id'] for m in profile['moveOrder'] if learned(d,m['id'],lv)];need(moves,'no natural legal candidate boss moves')
                b=basic if basic in moves else next((m for m in moves if m!=opening),moves[0]);s=sig if sig in moves else b
                guards.append(dict(species=name,level=lv,moves=moves,ability=d['abilities'][0],variant=variant,
                                  typedCadence=True,basic=b,signature=s,rhythm=rhythm,opening=opening if opening in moves else None,openingTurn=opening_turn))
            cases.append(dict(site=site,realm=realm,admissionLevel=level,players=players,guardians=guards,seeds=seeds,seedStart=seed_start))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(engine)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe engine path')
            z.extractall(p)
        results=[]
        for row in cases:
            inp=p/'input.json';inp.write_text(json.dumps(row))
            result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('study_reedglass_poliwag_stage33.cjs')),str(p),str(inp)],text=True,timeout=180))
            result.update(site=row['site'],realm=row['realm'],admissionLevel=row['admissionLevel']);results.append(result)
    outdata=dict(schema='origins/stage33-other-five-stock-solo-admission-study/1',stageArchiveSha256=STAGE,catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,
                 sites=results,actualNativeServer=False,actualNativeClient=False,actualNativeCloneInvoked=False,actualClassEffect=False,authorization=False,stockStatsUnmodified=True)
    with out.open('x') as f:json.dump(outdata,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('stage','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32);p.add_argument('--seed-start',type=int,default=1);p.add_argument('--site',action='append')
    a=p.parse_args();run(a.stage,a.catalog,a.jar,a.node,a.seeds,a.out,a.seed_start,a.site)
