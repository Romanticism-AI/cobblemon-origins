"""Finite battle-copy scenario design study; no actual saved move or eligibility grant.
F003 natural Splash-only and F007 Teleport-only remain explicit special holds.
"""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,subprocess
from study_stage33_reedglass_root_coverage import verify_geometry as verify_reedglass
from study_stage33_realm_l3_pair_root_coverage import verify_geometry as verify_regions,SITES,ACCESSIBLE
from study_stage33_reedglass_pair_balance import CATALOG,JAR,SHOWDOWN,native_index,norm,sha,need
PROFILES={
 'reedglass':('Zapdos',('Bulbasaur','Pidgey','Geodude'),('Poliwag',3,'damp',['bubble','watersport']),('Lotad',2,'raindish',['astonish']),'bubble','bubble','astonish','watersport',1,1,1),
 'moraine':('Articuno',SITES['moraine'][2],*SITES['moraine'][3][2][1:]),
 'cinderline':('Moltres',SITES['cinderline'][2],*ACCESSIBLE['cinderline'][2][1:])
}
LIMITED={'Magikarp':('F003','splash','tackle',35,(0,3,5)),'Abra':('F007','teleport','confusion',25,(0,1,2))}
def run(geometry,catalog,jar,out,node,seeds,seed_start):
    verify_reedglass(geometry);w=verify_regions(geometry)
    need(sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR and 16<=seeds<=32 and 1<=seed_start<=10000,'wrong exact reviewed inputs')
    registry={r['species']:r for r in json.loads(catalog.read_bytes())['registry']};idx=native_index(jar)
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong actual stock engine')
        def data(name):return json.loads(z.read(idx[norm(name)]))
        def natural(name):return list(dict.fromkeys(m.split(':')[1] for m in data(name)['moves'] if m.split(':')[0].isdigit() and int(m.split(':')[0])<=3))
        def mon(name,realm):
            d=data(name);r=registry[name];need(realm in r['realms'],'foreign native root')
            return dict(species=name,level=3,ability=d['abilities'][0],moves=natural(name)[:4],root=r['id'],role=r['class'])
        def wild(spec):
            name,level,ability,moves=spec;d=data(name)
            need(ability in d['abilities'] and all(any(m.split(':')[0].isdigit() and int(m.split(':')[0])<=level and m.split(':')[1]==move for m in d['moves']) for move in moves),'illegal natural guardian profile')
            return dict(species=name,level=level,ability=ability,moves=moves)
        cases=[]
        for site,(realm,peers,g,s,basic,sig,helper,opening,ot,rhythm,pressure) in PROFILES.items():
            for species,(root,status,move,maxpp,options) in LIMITED.items():
                if realm not in registry[species]['realms']:continue
                need(registry[species]['id']==root and natural(species)==[status],'changed exact natural no-damage root')
                for charges in options:
                    for peer in peers:
                        for seat in (1,3):
                            candidate=mon(species,realm)
                            if charges:
                                candidate.update(moves=[status,move],scenarioAffordance=move,scenarioPp=charges,scenarioMaxPp=maxpp)
                            cases.append(dict(label=f'{site}:{root}:{charges}:{peer}:{seat}',site=site,variant=f'{root}-finite-{charges}',rootSeat=seat,
                                root=candidate,partner=mon(peer,realm),guardian=wild(g),support=wild(s),basic=basic,signature=sig,supportBasic=helper,
                                opening=opening,openingTurn=ot,rhythm=rhythm,pressureRhythm=pressure,offsetMode='typed',coordinated=False,fixedDamageSelection=True))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(engine)) as z:
            for f in z.infolist():
                x=(p/f.filename).resolve();need(p.resolve() in x.parents or x==p.resolve(),'unsafe bundled engine')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=cases,seeds=seeds,seedStart=seed_start)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('study_fulgar_stock_counterplay.cjs')),str(p),str(inp)],text=True,timeout=300))
    result.update(schema='origins/stage33-l3-finite-root-pair-stock-study/1',geometrySha256=sha(geometry.read_bytes()),rawPairedWitnesses=dict(**w,reedglass=225),
        cobblemonSha256=JAR,showdownSha256=SHOWDOWN,catalogSha256=CATALOG,approval=False,actualNativeClient=False,actualNativeBattle=False,
        actualNativeServer=False,actualNativeSafeCopy=False,actualSavedMoveMutation=False,scenarioHypothesisOnly=True,actualClassEffect=False)
    with out.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('geometry','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32);p.add_argument('--seed-start',type=int,default=1201)
    a=p.parse_args();run(a.geometry,a.catalog,a.jar,a.out,a.node,a.seeds,a.seed_start)
