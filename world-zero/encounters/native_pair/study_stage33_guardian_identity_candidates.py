"""Distinct same-species thematic boss proposals without removing natural elemental signatures."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,subprocess
from verify_reedglass_optional_pair import CATALOG,JAR,sha,need
from simulate_guardian_multi import SHOWDOWN,PAIRS,MOVES,norm,learned
from study_guardian_multi_balance import EXTRA,EXTRA_MOVES
from rooted_guardians import native_index
from check_stage33_guardian_witnesses import STAGE
# site: realm, char admission, proposed native guardian, support, moves,
# opening, steady/pressure signature cadence; all explicit unapproved.
DRAFTS={
 'moraine':('Articuno',3,('Swinub',5,'oblivious',('tackle','powdersnow','odorsleuth')),( 'Swinub',3,'oblivious',('tackle',)), 'tackle','powdersnow','odorsleuth',1,4,3,'tackle'),
 'cinderline':('Moltres',3,('Numel',5,'oblivious',('tackle','ember','growl')),('Numel',3,'oblivious',('tackle',)), 'tackle','ember','growl',1,4,3,'tackle'),
 'iceglass':('Articuno',6,('Snorunt',6,'innerfocus',('astonish','powdersnow','leer')),('Swinub',4,'oblivious',('tackle',)), 'astonish','powdersnow','leer',1,3,3,'tackle'),
 'fulgar':('Zapdos',6,('Magnemite',7,'magnetpull',('tackle','thundershock')),('Poliwag',4,'waterabsorb',('watergun',)), 'tackle','thundershock',None,0,4,3,'watergun'),
 'blackglass':('Moltres',6,('Rhyhorn',6,'lightningrod',('tackle','smackdown','tailwhip')),('Numel',4,'oblivious',('tackle',)), 'tackle','smackdown','tailwhip',1,4,3,'tackle'),
 'whiteout':('Articuno',10,('Sneasel',10,'innerfocus',('scratch','feintattack','leer')),('Snorunt',8,'innerfocus',('astonish',)), 'scratch','feintattack','leer',1,3,2,'astonish'),
 'thunderhead':('Zapdos',10,('Luxray',10,'rivalry',('tackle','thundershock','charge')),('Magnemite',8,'magnetpull',('tackle',)), 'tackle','thundershock','charge',1,3,2,'tackle'),
 'ashencrown':('Moltres',10,('Camerupt',10,'solidrock',('ember','flameburst','growl')),('Numel',5,'oblivious',('tackle',)), 'ember','flameburst','growl',1,4,3,'tackle'),
}
EXPANDED={
 'Piplup':('pound','bubble','watergun'),'Swinub':('tackle','mudslap','powdersnow','flail'),
 'Psyduck':('scratch','bubble','watergun','confusion'),'Sneasel':('scratch','feintattack'),'Machop':('lowkick','karatechop','revenge'),
 'Riolu':('quickattack','feint','metalclaw'),'Magnemite':('tackle','thundershock','magnetbomb'),
 'Numel':('tackle','magnitude','ember'),'Gible':('tackle','dragonrage','sandtomb'),'Axew':('scratch','dragonrage','bite','assurance'),
 'Larvitar':('chipaway','tackle','rockthrow','payback'),'Petilil':('absorb','megadrain','helpinghand'),
 'Buizel':('sonicboom','tackle'),'Deino':('tackle','dragonrage','dragonbreath','bite'),
}
FIXED_GUARDIAN_ONLY={"dragonrage","sonicboom"}
FIXED_SAMPLES={"Articuno":(("Buizel","Togepi"),),"Moltres":(("Deino","Petilil"),),"Zapdos":()}
def run(stage,catalog,jar,node,seeds,out,seed_start=1,expanded=False,fixed_guardian_only=False):
    need(sha(stage.read_bytes())==STAGE and sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR,'wrong exact native inputs')
    need(32<=seeds<=64 and 1<=seed_start<=10000,'bounded fixed seeds')
    roots={norm(r['species']):r for r in json.loads(catalog.read_bytes())['registry']};idx=native_index(jar)
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong bundled engine')
        def mon(spec):
            name,lv,ability,moves=spec;d=json.loads(z.read(idx[norm(name)]))
            need(ability in d['abilities'] and not ability.startswith('h:') and all(learned(d,m,lv) for m in moves),'illegal native themed stock proposal '+name)
            return dict(species=name,level=lv,moves=moves,ability=ability)
        def rootmon(name,lv,realm):
            d=json.loads(z.read(idx[norm(name)]));r=roots[norm(name)];m=[x for x in ((MOVES|EXTRA_MOVES|EXPANDED) if expanded else (MOVES|EXTRA_MOVES))[name] if learned(d,x,lv)]
            original=list(m)
            if fixed_guardian_only:m=[x for x in m if x not in FIXED_GUARDIAN_ONLY]
            need(0<len(m)<=4 and realm in r['realms'],'wrong same-realm natural root')
            return dict(species=name,level=lv,moves=m,ability=d['abilities'][0],root=r['id'],role=r['class'],originalNaturalCandidateMoves=original)
        cases=[]
        for site,(realm,lv,guard,helper,basic,sig,opening,ot,rhythm,pressure,sbase) in DRAFTS.items():
            g,s=mon(guard),mon(helper)
            for first,second in (*PAIRS[realm],*EXTRA[realm],*(FIXED_SAMPLES[realm] if expanded else ())):
                for a,b in ((first,second),(second,first)):
                    cases.append(dict(label=f'{site}:identity:{a}:{b}',site=site,variant='fixed-damage-guardian-only-availability-draft' if fixed_guardian_only else 'expanded-natural-stock-thematic-draft' if expanded else 'separate-stock-thematic-identity-draft',rootSeat=1,root=rootmon(a,lv,realm),
                        partner=rootmon(b,lv,realm),guardian=g,support=s,basic=basic,signature=sig,supportBasic=sbase,rhythm=rhythm,pressureRhythm=pressure,
                        offsetMode='run-parity-cadence',coordinated=False,allyMagnitude=expanded,fixedDamageSelection=expanded,opening=opening,openingTurn=ot))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(engine)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe engine archive')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=cases,seeds=seeds,seedStart=seed_start)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('study_fulgar_stock_counterplay.cjs')),str(p),str(inp)],text=True,timeout=300))
    result.update(schema='origins/stage33-same-species-thematic-identity-study/1',stageArchiveSha256=STAGE,catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,
                  actualNativeServer=False,actualNativeClient=False,actualClassEffect=False,authorization=False,stockStatsUnmodified=True,expandedNaturalDamageLoadouts=expanded,fixedDamageGuardianAvailabilityProposal=sorted(FIXED_GUARDIAN_ONLY) if fixed_guardian_only else [],originalPersistedMovesMutated=False)
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('stage','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32);p.add_argument('--seed-start',type=int,default=161);p.add_argument('--expanded',action='store_true');p.add_argument('--fixed-guardian-only',action='store_true')
    a=p.parse_args();run(a.stage,a.catalog,a.jar,a.node,a.seeds,a.out,a.seed_start,a.expanded or a.fixed_guardian_only,a.fixed_guardian_only)
