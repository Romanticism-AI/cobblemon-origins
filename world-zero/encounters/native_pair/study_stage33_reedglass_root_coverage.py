"""Independent L3 released-engine ordinary-root coverage; no live activation.
Stock level/stat/PP unchanged. Pair candidate 5+5 mixed abilities are *not*
adopted into the original Water Absorb manifest or native bridge.
"""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,subprocess
from study_stage33_reedglass_pair_balance import verify_geometry,CATALOG,JAR,SHOWDOWN,native_index,norm,sha,need
PARTNERS=('Bulbasaur','Pidgey','Geodude')
VARIANTS=(('historical-waterabsorb-waterabsorb',('Poliwag',5,'waterabsorb',['watergun']),('Poliwag',5,'waterabsorb',['watergun']),None),
          ('mixed-waterabsorb-damp',('Poliwag',5,'waterabsorb',['watergun']),('Poliwag',5,'damp',['watergun']),None),
          ('both-damp',('Poliwag',5,'damp',['watergun']),('Poliwag',5,'damp',['watergun']),None))
LOWER=(
 ('water-current-l4-l3',('Poliwag',4,'damp',['watergun','watersport']),('Poliwag',3,'damp',['bubble']),'watersport'),
 ('bubble-current-l3-l3',('Poliwag',3,'damp',['bubble','watersport']),('Poliwag',3,'damp',['bubble']),'watersport'),
 ('bubble-current-l3-l2',('Poliwag',3,'damp',['bubble','watersport']),('Poliwag',2,'damp',['bubble']),'watersport'),
 ('reed-current-l3-l3-lotad',('Poliwag',3,'damp',['bubble','watersport']),('Lotad',3,'raindish',['astonish']),'watersport'),
 ('reed-current-l3-l2-lotad',('Poliwag',3,'damp',['bubble','watersport']),('Lotad',2,'raindish',['astonish']),'watersport'),
)
def study(geometry,catalog,jar,out,node,seeds,seed_start,selected=None,lower=False,variant_selection=None):
    verify_geometry(geometry)
    need(sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR and 4<=seeds<=32 and 1<=seed_start<=10000,'exact review inputs/seeds')
    roots={r['species']:r for r in json.loads(catalog.read_bytes())['registry'] if 'Zapdos' in r['realms']};need(len(roots)==39,'wrong exact eligible root census')
    explicit_selection=selected is not None
    selected=tuple(roots) if selected is None else tuple(selected)
    need(selected and len(set(selected))==len(selected) and all(n in roots for n in selected),'unknown eligible root')
    idx=native_index(jar)
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong actual stock engine')
        def mon(name):
            d=json.loads(z.read(idx[norm(name)]));r=roots[name]
            all_moves=list(dict.fromkeys(m.split(':')[1] for m in d['moves'] if m.split(':')[0].isdigit() and int(m.split(':')[0])<=3))
            need(len(all_moves)>0,'no legal natural candidate')
            return dict(species=name,level=3,ability=d['abilities'][0],moves=all_moves[:4],availableNaturalMoves=all_moves,root=r['id'],role=r['class'])
        def wild(spec):
            name,level,ability,moves=spec;d=json.loads(z.read(idx[norm(name)]))
            need(ability in d['abilities'] and all(any(m.split(':')[0].isdigit() and int(m.split(':')[0])<=level and m.split(':')[1]==move for m in d['moves']) for move in moves),'non-natural candidate')
            return dict(species=name,level=level,ability=ability,moves=moves)
        cases=[]
        variants=LOWER if lower else VARIANTS
        if variant_selection is not None:
            variants=tuple(v for v in variants if v[0]==variant_selection);need(len(variants)==1,'unknown profile variant')
        for variant,a,b,opening in variants:
            for name in selected:
                for partner in PARTNERS:
                    if partner==name:continue
                    for seat in (1,3):
                        cases.append(dict(label=f'reedglass:{variant}:{name}:{partner}:p{seat}',site='reedglass',variant=variant,rootSeat=seat,
                            root=mon(name),partner=mon(partner),guardian=wild(a),support=wild(b),basic=a[3][0],signature=a[3][0],supportBasic=b[3][0],
                            rhythm=1,pressureRhythm=1,offsetMode='typed',coordinated=False,opening=opening,openingTurn=1 if opening else 0,fixedDamageSelection=True))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(engine)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe exact engine')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=cases,seeds=seeds,seedStart=seed_start)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('study_fulgar_stock_counterplay.cjs')),str(p),str(inp)],text=True,timeout=300))
    result.update(schema='origins/stage33-reedglass-eligible-root-coverage-study/1',roots=39,partnerArchetypes=PARTNERS,
        ordinaryNaturalMovesFirstFour=True,actualClassEffects=False,actualNativeServer=False,actualNativeClient=False,actualNativeBattle=False,
        approval=False,activation=False,geometrySha256=sha(geometry.read_bytes()),cobblemonSha256=JAR,showdownSha256=SHOWDOWN,catalogSha256=CATALOG,
        noAbilityChangesToPublishedProfile=True)
    if explicit_selection or lower:result['selectedRoots']=selected
    with out.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('geometry','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=8);p.add_argument('--seed-start',type=int,default=401);p.add_argument('--root',action='append');p.add_argument('--lower',action='store_true');p.add_argument('--variant')
    a=p.parse_args();study(a.geometry,a.catalog,a.jar,a.out,a.node,a.seeds,a.seed_start,a.root,a.lower,a.variant)
