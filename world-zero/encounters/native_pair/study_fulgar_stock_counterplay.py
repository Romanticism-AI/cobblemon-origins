"""Exact native Fulgar species, admission levels, both seat orders and stock tactics."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess
from verify_reedglass_optional_pair import CATALOG,JAR,sha,need
from simulate_guardian_multi import SHOWDOWN,learned,norm
from rooted_guardians import native_index
from check_stage33_guardian_witnesses import STAGE
PARTNERS={
 'Geodude':('tackle',), 'Psyduck':('scratch','watergun','confusion'),
 'Croagunk':('mudslap','mudbomb','poisonsting'), 'Machop':('lowkick','karatechop'),
 'Diglett':('scratch',), 'Shinx':('tackle','thundershock'),
 'Dreepy':('astonish','bite','quickattack'), 'Rowlet':('tackle','leafage','astonish'),
 'Bulbasaur':('tackle','vinewhip'), 'Solosis':('confusion',),
 'Budew':('absorb','megadrain'), 'Chikorita':('tackle','razorleaf'),
}
VARIANTS={
 'canonical-native-policy':(8,5,2,'typed',False),
 'canonical-coordinated':(8,5,2,'typed',True),
 'canonical-separated-cadence':(8,5,2,'separate-cadence',True),
 'stock-level7-support4':(7,4,3,'separate-cadence',True),
 'stock-level6-support4':(6,4,3,'separate-cadence',True),
 'stock-level6-support3':(6,3,3,'separate-cadence',True),
 'stock-level6-support4-run-parity':(6,4,3,'run-parity-cadence',True,2,False),
 'stock-level6-support3-run-parity':(6,3,3,'run-parity-cadence',True,2,False),
 'stock-level6-support4-rhythm4-magnitude':(6,4,4,'run-parity-cadence',True,3,True),
 'stock-level6-support4-rhythm4-magnitude-uncoordinated':(6,4,4,'run-parity-cadence',False,3,True),
 'stock-level7-support4-rhythm4-magnitude':(7,4,4,'run-parity-cadence',True,3,True),
 'stock-level7-support5-rhythm4-magnitude':(7,5,4,'run-parity-cadence',True,3,True),
 'stock-level6-support5-rhythm4-magnitude':(6,5,4,'run-parity-cadence',True,3,True),
 'stock-level8-support4-rhythm4-magnitude':(8,4,4,'run-parity-cadence',True,3,True),
 'stock-level8-support5-rhythm4-magnitude':(8,5,4,'run-parity-cadence',True,3,True),
 'stock-level6-support3-rhythm4-magnitude':(6,3,4,'run-parity-cadence',True,3,True),
}
def run(stage,catalog,jar,node,seeds,out,seed_start=1,variants=None,levels=(6,8)):
    need(sha(stage.read_bytes())==STAGE and sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR,'wrong exact staged/native inputs')
    need(32<=seeds<=64 and 1<=seed_start<=10000,'32+ bounded fixed seeds')
    roots={norm(r['species']):r for r in json.loads(catalog.read_bytes())['registry']};idx=native_index(jar)
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong pinned engine')
        def mon(name,level,moves,scenario=False):
            d=json.loads(z.read(idx[norm(name)]));r=roots[norm(name)]
            legal=[m for m in moves if learned(d,m,level)]
            need(legal and 'Zapdos' in r['realms'] and 1<=level<=10,'illegal natural same-realm stock root')
            if scenario:
                need(r['id']=='F003' and legal==['splash'] and not learned(d,'tackle',level),'only F003 finite copy proposal')
                legal.append('tackle')
            return dict(species=name,root=r['id'],role=r['class'],level=level,moves=legal,ability=d['abilities'][0],scenarioAffordance='tackle' if scenario else None,scenarioPp=5 if scenario else None)
        need({roots[norm(k)]['class'] for k in PARTNERS}=={'Guardian','Warrior','Rogue','Hunter','Mage','Priest'},'all six roles')
        cases=[]
        for variant,config in VARIANTS.items():
            g,s,rhythm,offset,coord=config[:5];pressure,ally=config[5:] if len(config)>5 else (2,False)
            if variants and variant not in variants:continue
            for level in levels:
                for name,moves in PARTNERS.items():
                    for seat in (1,3):
                        cases.append(dict(label=f'{variant}:{level}:{name}:seat{seat}',variant=variant,site='fulgar',rootSeat=seat,root=mon('Magikarp',level,['splash'],True),
                            partner=mon(name,level,(*moves,'magnitude') if ally and name in ('Geodude','Diglett') else moves),guardian=mon('Magnemite',g,['tackle','thundershock']),support=mon('Poliwag',s,['watergun']),
                            basic='tackle',signature='thundershock',supportBasic='watergun',rhythm=rhythm,offsetMode=offset,coordinated=coord,pressureRhythm=pressure,allyMagnitude=ally,opening=None,openingTurn=0))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(engine)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe pinned engine path')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=cases,seeds=seeds,seedStart=seed_start)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_suffix('.cjs')),str(p),str(inp)],text=True,timeout=300))
    result.update(schema='origins/fulgar-stock-counterplay-stage33-study/1',stageArchiveSha256=STAGE,catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,
                  actualNativeServer=False,actualNativeClient=False,actualNativeCloneInvoked=False,actualClassEffect=False,authorization=False,stockStatsUnmodified=True)
    with out.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('stage','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32);p.add_argument('--seed-start',type=int,default=1)
    p.add_argument('--variant',action='append');p.add_argument('--level',type=int,action='append')
    a=p.parse_args();run(a.stage,a.catalog,a.jar,a.node,a.seeds,a.out,a.seed_start,a.variant,a.level or (6,8))
