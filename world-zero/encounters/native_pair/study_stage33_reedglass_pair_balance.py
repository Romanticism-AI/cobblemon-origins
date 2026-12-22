"""Actual released stock engine admission-level Reedglass optional pair draft.
No actual guardian assignment or native activation.
"""
from argparse import ArgumentParser
from io import BytesIO
import json,subprocess
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from verify_reedglass_optional_pair import ROOT,CATALOG,JAR,sha,need
from simulate_guardian_multi import SHOWDOWN,PAIRS,MOVES,norm,learned
from study_guardian_multi_balance import EXTRA,EXTRA_MOVES
from rooted_guardians import native_index
from check_stage33_guardian_witnesses import STAGE,GEOMETRY,records,payload,chunk_key,decode,AIR
MANIFEST='bf9b66ed3b5122c2945f2461b8383ab8bec8a286db79e36c9864eaaafcbb868b'
DRAFTS=(
 ('historical-poliwag-l5-pair',('Poliwag',5,'waterabsorb',('watergun',)),('Poliwag',5,'waterabsorb',('watergun',)),'watergun','watergun','watergun',None),
 ('water-current-l4-guardian-l3-support',('Poliwag',4,'damp',('watergun','watersport')),('Poliwag',3,'damp',('bubble',)),'watergun','watergun','bubble','watersport'),
 ('bubble-current-l3-guardian-l3-support',('Poliwag',3,'damp',('bubble','watersport')),('Poliwag',3,'damp',('bubble',)),'bubble','bubble','bubble','watersport'),
 ('bubble-current-l3-guardian-l2-support',('Poliwag',3,'damp',('bubble','watersport')),('Poliwag',2,'damp',('bubble',)),'bubble','bubble','bubble','watersport'),
 ('lotad-current-l3-guardian-l3-support',('Poliwag',3,'damp',('bubble','watersport')),('Lotad',3,'raindish',('astonish',)),'bubble','bubble','astonish','watersport'),
 ('water-current-l4-guardian-l3-lotad',('Poliwag',4,'damp',('watergun','watersport')),('Lotad',3,'raindish',('astonish',)),'watergun','watergun','astonish','watersport'),
)
def verify_geometry(geometry):
    need(sha(geometry.read_bytes())==GEOMETRY,'wrong exact Stage33 geometry')
    raw=Path(__file__).with_name('reedglass-optional-pair-31db-stage33.json').read_bytes()
    need(sha(raw)==MANIFEST,'wrong exact distinct Stage33 Reedglass paired geometry')
    row=json.loads(raw)['physicalRows'][0];region='region/r.2.1.mca'
    with ZipFile(geometry) as z:
        need(len(z.namelist())==len(set(z.namelist())),'duplicate native archive member')
        native=z.read(region)
    need(sha(native)==row['stage33RegionSha256'][region],'changed independent native region')
    by_chunk=records(native)
    @lru_cache(None)
    def cells(cx,cz):
        packed=by_chunk.get(chunk_key(cx,cz))
        need(packed is not None,'missing exact native chunk')
        return decode(payload(packed),cx,cz)
    seen=set()
    for x,y,z,name in row['witnesses']:
        need((x,y,z) not in seen and cells(x//16,z//16).get((x%16,y,z%16),AIR)==name,'changed exact Reedglass arena cell')
        seen.add((x,y,z))
    need(len(seen)==225,'incomplete exact Reedglass native witness inventory')
    return len(seen)
def study(geometry,catalog,jar,out,node,seeds,seed_start):
    need(sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR,'wrong exact native inputs')
    verify_geometry(geometry)
    need(32<=seeds<=64 and 1<=seed_start<=10000,'bounded fixed seeds')
    roots={norm(r['species']):r for r in json.loads(catalog.read_bytes())['registry']};idx=native_index(jar)
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong exact released engine')
        def mon(spec):
            name,lv,ability,moves=spec;d=json.loads(z.read(idx[norm(name)]))
            need(ability in d['abilities'] and not ability.startswith('h:') and all(learned(d,m,lv) for m in moves),'illegal native stock proposal '+name)
            return dict(species=name,level=lv,moves=moves,ability=ability)
        def rootmon(name):
            d=json.loads(z.read(idx[norm(name)]));r=roots[norm(name)];m=[x for x in (MOVES|EXTRA_MOVES)[name] if learned(d,x,3)]
            need(0<len(m)<=4 and 'Zapdos' in r['realms'],'no ordinary natural root moves '+name)
            return dict(species=name,level=3,moves=m,ability=d['abilities'][0],root=r['id'],role=r['class'])
        cases=[]
        for variant,g,s,basic,signature,support,opening in DRAFTS:
            for first,second in (*PAIRS['Zapdos'],*EXTRA['Zapdos']):
                for a,b in ((first,second),(second,first)):
                    cases.append(dict(label=f'reedglass:{variant}:{a}:{b}',site='reedglass',variant=variant,rootSeat=1,
                        root=rootmon(a),partner=rootmon(b),guardian=mon(g),support=mon(s),basic=basic,signature=signature,supportBasic=support,
                        rhythm=1,pressureRhythm=1,offsetMode='typed',coordinated=False,opening=opening,openingTurn=1 if opening else 0))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(engine)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe engine archive')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=cases,seeds=seeds,seedStart=seed_start)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('study_fulgar_stock_counterplay.cjs')),str(p),str(inp)],text=True,timeout=300))
    result.update(schema='origins/stage33-reedglass-pair-stock-admission-study/1',stageArchiveSha256=STAGE,mapGeometrySha256=GEOMETRY,geometryManifestSha256=MANIFEST,
        catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,canonicalSoloUnchanged=True,actualNativeServer=False,actualNativeClient=False,
        actualClassEffect=False,ordinaryRootsOnly=True,authorization=False,stockStatsUnmodified=True)
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('geometry','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32);p.add_argument('--seed-start',type=int,default=301)
    a=p.parse_args();study(a.geometry,a.catalog,a.jar,a.out,a.node,a.seeds,a.seed_start)
