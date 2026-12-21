"""Keep the original proposed Poliwag species; stock legal levels/moves/abilities only."""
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
MOVES={
 'Geodude':('tackle','magnitude'),'Igglybuff':('pound',),'Magikarp':('splash',),'Pidgey':('tackle',),'Psyduck':('scratch','bubble','watergun'),
 'Rattata':('tackle','quickattack'),'Aron':('tackle','metalclaw'),'Beldum':('tackle',),'Budew':('absorb','megadrain'),
 'Bulbasaur':('tackle','vinewhip'),'Chikorita':('tackle','razorleaf'),'Croagunk':('mudslap','poisonsting','mudbomb'),'Dreepy':('astonish','bite','quickattack'),
 'Duskull':('astonish',),'Lotad':('astonish','bubble','absorb'),'Machop':('lowkick','karatechop'),'Pichu':('thundershock',),
 'Rookidee':('peck',),'Rowlet':('tackle','leafage'),'Shinx':('tackle','thundershock'),'Shroomish':('absorb','tackle'),
 'Poliwag':('bubble','watergun'),'Diglett':('scratch','magnitude')
}
VARIANTS=(
 ('canonical-L5-waterabsorb-watergun',5,'waterabsorb',('watergun',),None),
 ('L3-waterabsorb-watergun',3,'waterabsorb',('watergun',),None),
 ('L3-damp-watergun',3,'damp',('watergun',),None),
 ('L3-damp-bubble',3,'damp',('bubble',),None),
 ('L3-damp-bubble-water-sport-opening',3,'damp',('bubble','watersport'),'bubble'),
 ('L3-waterabsorb-bubble-water-sport-opening',3,'waterabsorb',('bubble','watersport'),'bubble'),
 ('L4-damp-watergun',4,'damp',('watergun',),None),
 ('L4-damp-bubble',4,'damp',('bubble',),None),
 ('L5-damp-watergun',5,'damp',('watergun',),None),
 ('L6-damp-pound-neutral-with-ghost-fallback',6,'damp',('pound','watergun'),'pound'),
 ('L6-waterabsorb-pound-neutral-with-ghost-fallback',6,'waterabsorb',('pound','watergun'),'pound'),
)
def run(stage,catalog,jar,node,seeds,out,seed_start=1,variants=None,levels=(3,5)):
    need(sha(stage.read_bytes())==STAGE and sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR,'wrong exact stage/native inputs')
    need(32<=seeds<=64 and 1<=seed_start<=10000,'bounded 32+ fixed seeds')
    roots={norm(r['species']):r for r in json.loads(catalog.read_bytes())['registry']};idx=native_index(jar)
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong bundled engine')
        def mon(name,level,moves,ability=None,clone=False):
            d=json.loads(z.read(idx[norm(name)]));r=roots[norm(name)]
            legal=[m for m in moves if learned(d,m,level)]
            need(legal and 'Zapdos' in r['realms'],'wrong natural same-realm player/guardian')
            if clone:
                need(r['id']=='F003' and legal==['splash'] and not learned(d,'tackle',level),'wrong finite scenario')
                legal.append('tackle')
            ability=ability or d['abilities'][0];need(ability in d['abilities'] and not ability.startswith('h:'),'wrong legal stock ability')
            return dict(species=name,root=r['id'],role=r['class'],level=level,moves=legal,ability=ability,scenarioAffordance='tackle' if clone else None,scenarioPp=5 if clone else None)
        players=[mon(n,l,m,clone=n=='Magikarp') for l in levels for n,m in MOVES.items()]
        need({x['role'] for x in players}=={'Guardian','Warrior','Rogue','Hunter','Mage','Priest'},'all 6 roles')
        guards=[]
        for variant,l,ability,moves,primary in VARIANTS:
            if variants and variant not in variants:continue
            g=mon('Poliwag',l,moves,ability);need(len(g['moves'])==len(moves),'illegal guardian natural move')
            g.update(variant=variant,primary=primary)
            if primary and primary=='pound':g['primaryAgainstGhost']='watergun'
            if variant.endswith('water-sport-opening'):g['opening']='watersport';g['openingTurn']=1
            guards.append(g)
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(engine)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe engine path')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(players=players,guardians=guards,seeds=seeds,seedStart=seed_start)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('study_reedglass_poliwag_stage33.cjs')),str(p),str(inp)],text=True,timeout=300))
    result.update(schema='origins/stage33-reedglass-same-species-stock-counterplay/1',stageArchiveSha256=STAGE,catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,
                  actualNativeServer=False,actualNativeClient=False,actualNativeCloneInvoked=False,actualClassEffect=False,authorization=False,stockStatsUnmodified=True)
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('stage','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32);p.add_argument('--seed-start',type=int,default=1);p.add_argument('--variant',action='append');p.add_argument('--level',type=int,action='append')
    a=p.parse_args();run(a.stage,a.catalog,a.jar,a.node,a.seeds,a.out,a.seed_start,a.variant,a.level or (3,5))
